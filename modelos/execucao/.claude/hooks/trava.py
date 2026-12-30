#!/usr/bin/env python3
"""Travas do agente de código (framework, seção 15). Um script, seis usos:

    python .claude/hooks/trava.py sessao     # SessionStart: mostra ao agente o passo ativo
    python .claude/hooks/trava.py editar     # PreToolUse em Edit|Write|MultiEdit|NotebookEdit (T2)
    python .claude/hooks/trava.py comando    # PreToolUse em Bash, PowerShell, Monitor, MCP e leitura (T2): o que o comando
                                             # escreve passa pela mesma regra; quem lê o comando é o leitor.py
    python .claude/hooks/trava.py parar      # Stop: não deixa encerrar com a verificação vermelha
    python .claude/hooks/trava.py conferir   # CI e pytest: confere o plano e o CLAUDE.md (T4/T5)
    python .claude/hooks/trava.py conferir-passo [raiz] [--staged "a.py b.py"]
                                             # pre-commit e CI (T3/T5, regra 16): proposta e autorizo do passo, causa e caso
                                             # na correção, nenhum remendo no código

Regras de construção (seção 15.4, "a trava que falha sem ninguém ver"):
- bloquear = código de saída 2 com o motivo no stderr; o código 1 NÃO bloqueia;
- falha fechada: erro ao ler o plano ou a entrada → bloqueia (exceto `sessao`, que só informa);
- só biblioteca padrão do Python: roda igual no Windows, no Linux e no CI.
"""
from __future__ import annotations

import fnmatch
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # a trava não deixa arquivo no projeto
sys.path.insert(0, str(Path(__file__).resolve().parent))
from leitor import Efeitos, Ilegivel, Leitor, Palavra  # noqa: E402


def comando_da_verificacao(cmd: str) -> list[str]:
    """A verificação do plano roda sem shell (Bandit B602): o comando vira lista, e `python` vira o Python atual."""
    partes = shlex.split(cmd, posix=os.name != "nt")
    if partes and partes[0] in ("python", "python3", "py"):
        partes[0] = sys.executable
    return partes

PLANO = "docs/plano-ativo.json"
# o que só o humano muda: o plano, as travas e as regras do agente
LIVRES = ["docs/plans/handoff.md"]  # dentro de docs/plans/, mas é o agente quem atualiza ao fim da sessão
PROTEGIDOS = [PLANO, "CLAUDE.md", "*/CLAUDE.md", "AGENTS.md", "*/AGENTS.md", ".env.keys", "*/.env.keys", "docs/plans/*", "docs/plans/**", ".claude/*", ".claude/**", ".githooks/*", ".githooks/**",
              ".github/workflows/*", ".github/workflows/**", "scripts/conferir_arvore.py",
              "docs/framework/*", "docs/framework/**", "scripts/trazer_framework.py",
              "scripts/auditar.py", "docs/auditorias/*", "docs/auditorias/**", ".git/*", ".git/**"]
REGISTROS = ("docs/auditorias/", "docs/evals/rodadas/")  # gravados pela auditoria e pelas rodadas, não à mão
ESTADOS = ["planejado", "implementado", "validado", "autorizado"]  # os mesmos do framework de IA
LIMITE_CLAUDE_MD = 200  # CLAUDE.md + o que ele importa + regras sem `paths` (tudo carrega na sessão)

DESLIGA_HOOKS = "disableAllHooks"  # nenhum comando cita; soma-se aos comandos_proibidos do plano
# ferramenta de MCP que só lê, pelo nome (get_, list_, search…); as outras agem fora do repositório
MCP_LE = re.compile(r"^([a-z0-9]+[-_])??(get|list|search|read|fetch|find|describe|explore|validate|resolve|query)([-_]|$)", re.I)


def bloquear(motivo: str) -> None:
    print(f"TRAVA: {motivo}", file=sys.stderr)
    sys.exit(2)


def raiz(entrada: dict) -> Path:
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or entrada.get("cwd") or os.getcwd()).resolve()


def ler_plano(r: Path) -> dict:
    plano = json.loads((r / PLANO).read_text(encoding="utf-8"))
    erros = validar_plano(plano)
    if erros:
        raise ValueError("; ".join(erros))
    return plano


def validar_plano(plano: dict) -> list[str]:
    erros = []
    passos = plano.get("passos")
    if not isinstance(passos, list) or not passos:
        return ["o plano não tem passos"]
    ids = [p.get("id") for p in passos]
    if len(set(ids)) != len(ids):
        erros.append("id de passo repetido")
    for p in passos:
        for campo in ("id", "titulo", "arquivos_permitidos", "criterio", "evidencia", "estado"):
            if campo not in p:
                erros.append(f"passo {p.get('id')}: falta '{campo}'")
        if p.get("estado") not in ESTADOS:
            erros.append(f"passo {p.get('id')}: estado '{p.get('estado')}' fora de {ESTADOS}")
    if plano.get("passo_ativo") not in [*ids, None]:
        erros.append("passo_ativo não existe na lista")
    return erros


def passo_ativo(plano: dict) -> dict | None:
    pid = plano.get("passo_ativo")
    return next((p for p in plano["passos"] if p["id"] == pid), None)


def autorizado(passo: dict) -> bool:
    """O sim do responsável é a palavra `autorizo`, escrita por ele no plano. O plano é protegido: o agente não a escreve."""
    return str((passo.get("autorizacao") or {}).get("texto", "")).strip().lower() == "autorizo"


def relativo(r: Path, caminho: str) -> str:
    p = Path(caminho)
    p = (r / p).resolve() if not p.is_absolute() else p.resolve()
    try:
        return p.relative_to(r).as_posix()
    except ValueError:
        return p.as_posix()  # fora do projeto: nunca casa com o permitido


def protegido(rel: str, plano: dict, arvore: bool = False) -> bool:
    """O que só o responsável muda. arvore: o comando alcança a pasta inteira (rm -r), então vale o que está dentro dela.
    Sem diferença de maiúscula, porque o Windows não faz diferença."""
    padroes = [p.lower() for p in [*PROTEGIDOS, *plano.get("protegidos_do_projeto", []), plano.get("plano") or PLANO]]
    alvo = rel.lower()
    if casa(alvo, LIVRES):
        return False
    return casa(alvo, padroes) or (arvore and (alvo == "." or any(p.startswith(alvo + "/") for p in padroes)))


def casa(rel: str, padroes: list[str]) -> bool:
    return any(fnmatch.fnmatch(rel, pad) for pad in padroes)


SUBSTITUIDO = re.compile(r"Substituído por `([^`]+)`")
SUBSTITUI = re.compile(r"Substitui:\*{0,2} `([^`]+)`")
CABECALHO = 12  # linhas do começo do plano em que a marca vale; no corpo, é só citação


def marca(plano: Path, padrao: re.Pattern[str]) -> str | None:
    achado = padrao.search("\n".join(plano.read_text(encoding="utf-8").splitlines()[:CABECALHO]))
    return Path(achado.group(1)).name if achado else None


def plano_que_vale(r: Path, plano: dict) -> tuple[str | None, str | None, str | None]:
    """O plano citado no plano-ativo.json, o que ele substitui e, se ele mesmo já foi substituído, por qual."""
    citado = plano.get("plano")
    if not citado or not (r / citado).is_file():
        return citado, None, None
    return citado, marca(r / citado, SUBSTITUI), marca(r / citado, SUBSTITUIDO)


def conferir_planos(r: Path, plano: dict) -> list[str]:
    """Plano que muda é substituído em arquivo novo, nunca editado: as duas marcas têm de fechar entre si."""
    erros, pasta = [], r / "docs/plans"
    for arq in sorted(pasta.glob("*.md")):
        if arq.name in ("README.md", "handoff.md"):
            continue
        novo, antigo = marca(arq, SUBSTITUIDO), marca(arq, SUBSTITUI)
        if novo and not (pasta / novo).is_file():
            erros.append(f"docs/plans/{arq.name} diz que foi substituído por {novo}, que não existe em docs/plans/")
        if antigo and not (pasta / antigo).is_file():
            erros.append(f"docs/plans/{arq.name} diz que substitui {antigo}, que não existe em docs/plans/")
        elif antigo and marca(pasta / antigo, SUBSTITUIDO) is None:
            erros.append(f"docs/plans/{antigo} foi substituído por {arq.name} e não tem a marca 'Substituído por' no começo")
    citado, _, substituido_por = plano_que_vale(r, plano)
    if substituido_por:
        erros.append(f"{PLANO} cita {citado}, que foi substituído por {substituido_por}")
    return erros


def entrada_do_hook() -> dict:
    texto = sys.stdin.read()
    return json.loads(texto) if texto.strip() else {}


# ---------------------------------------------------------------- usos

def sincronia(r: Path) -> str:
    """R0 automático: compara o local com o GitHub no início da sessão. Só avisa; nunca bloqueia nem altera nada.
    Duas sessões (notebook e nuvem) no mesmo projeto, uma sem ver a outra, foi a causa de regras velhas em uso."""
    def git(*args: str, limite: int = 5) -> subprocess.CompletedProcess:
        return subprocess.run(["git", *args], cwd=r, capture_output=True, text=True, timeout=limite, check=False)
    try:
        if git("rev-parse", "--abbrev-ref", "@{upstream}").returncode != 0:
            return "SINCRONIA: o ramo local não tem ramo remoto configurado; não dá para conferir se está atualizado."
        buscou = git("fetch", "--quiet", limite=15).returncode == 0
        contagem = git("rev-list", "--left-right", "--count", "@{upstream}...HEAD").stdout.split()
        atras, frente = int(contagem[0]), int(contagem[1])
    except Exception as e:  # sem git, sem rede ou lento: avisa e segue
        return f"SINCRONIA: não deu para conferir o local com o GitHub ({type(e).__name__})."
    avisos = []
    if not buscou:
        avisos.append("SINCRONIA: o git fetch falhou (rede?); a comparação abaixo usa o último estado conhecido.")
    if atras:
        avisos.append(f"ATENÇÃO, SINCRONIA: o local está {atras} commit(s) ATRÁS do GitHub. Antes de qualquer passo, "
                      "avise o responsável e proponha sincronizar (git stash, git pull, git stash pop; quem roda é ele). Regras, "
                      "plano e decisões do GitHub podem ser mais novos que os daqui.")
    if frente:
        avisos.append(f"SINCRONIA: o local tem {frente} commit(s) que não estão no GitHub; a outra sessão não os vê. "
                      "Avise o responsável: o git push é dele, ou seu só com o passo no estado 'autorizado'.")
    return "\n".join(avisos)


def fora_do_linux(pasta: str, windows: bool) -> str:
    """O ambiente de trabalho é o Linux; no Windows, o WSL, com o projeto na pasta do Linux (framework, seção 15.8)."""
    if windows:
        return "AMBIENTE: esta sessão roda no Windows. O projeto fica no WSL, e os comandos rodam lá. Avise o responsável."
    if re.match(r"/mnt/[a-z]/", pasta):
        return "AMBIENTE: o projeto está no disco do Windows (/mnt/). Ele fica na pasta do Linux, em /home, dentro do WSL. Avise o responsável."
    return ""


def bibliotecas(r: Path) -> str:
    """As bibliotecas instaladas contra o requirements.txt, com a mesma conferência da auditoria. Só avisa."""
    if not (r / "scripts/auditar.py").is_file() or not (r / "requirements.txt").is_file():
        return ""
    sys.path.insert(0, str(r / "scripts"))
    import auditar
    certo, detalhe = auditar.bibliotecas(r)
    return "" if certo else (f"AMBIENTE diferente do requirements.txt, e os testes não valem até corrigir: {detalhe}. Ative o .venv antes de "
                             "abrir o Claude Code (source .venv/bin/activate) ou rode python -m pip install -r requirements.txt.")


def sessao() -> None:
    try:
        entrada = entrada_do_hook()
        r = raiz(entrada)
        plano = ler_plano(r)
        p = passo_ativo(plano)
        if p is None:
            texto = (f"Nenhum passo ativo em {PLANO}. Não edite arquivos: peça ao responsável para ativar um passo.")
        else:
            aviso_sim = "" if autorizado(p) else (
                f"SEM AUTORIZO: o passo {p['id']} não tem o 'autorizo' do responsável no campo autorizacao. Nada pode ser "
                "editado, nem pelo terminal. Apresente a proposta do passo e espere.\n")
            citado, substitui, substituido_por = plano_que_vale(r, plano)
            vale = f"PLANO QUE VALE: {citado or 'não citado'}\n"
            if substitui:
                vale += f"Ele substitui {substitui}: o que o plano antigo dizia não vale mais; siga só o novo.\n"
            if substituido_por:
                vale = (f"PARE: o plano ativo aponta {citado}, que foi substituído por {substituido_por}. Não execute "
                        "nada e avise o responsável.\n")
            versao = r / "docs/framework/VERSAO"
            if versao.is_file():
                achado = re.search(r"^framework-chatbot ([0-9a-f]{7})", versao.read_text(encoding="utf-8"), re.MULTILINE)
                vale += (f"Framework para consulta: docs/framework/ (versão {achado.group(1) if achado else 'ilegível'}); abra "
                         "só a parte do assunto.\n")
            texto = (f"{vale}{aviso_sim}PASSO ATIVO {p['id']} ({p['estado']}): {p['titulo']}\n"
                     f"Arquivos permitidos: {', '.join(p['arquivos_permitidos'])}\n"
                     f"Ferramentas externas permitidas: {', '.join(p.get('ferramentas_permitidas', [])) or 'nenhuma'}\n"
                     f"Critério de pronto: {p['criterio']}\nEvidência exigida: {p['evidencia']}\n"
                     "Fora destes arquivos, as edições são bloqueadas. O plano, o AGENTS.md, o CLAUDE.md e as "
                     "travas só o responsável muda. Terminou: mostre a evidência e pare; quem muda o estado é o responsável.")
    except Exception as e:  # sessão só informa; não bloqueia a abertura
        texto = f"ATENÇÃO: {PLANO} ilegível ({e}). As edições ficarão bloqueadas até o plano ser corrigido."
    try:
        r = raiz({})
        aviso = "\n".join(a for a in (fora_do_linux(r.as_posix(), os.name == "nt"), bibliotecas(r), sincronia(r)) if a)
    except Exception as e:
        aviso = f"AMBIENTE: não deu para conferir ({type(e).__name__})."
    if aviso:
        texto = aviso + "\n\n" + texto
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": texto}},
                     ensure_ascii=False))
    sys.exit(0)


def exigir_autorizo(p: dict | None) -> None:
    if p is not None and not autorizado(p):
        bloquear(f"passo {p['id']} sem o 'autorizo' do responsável no campo autorizacao; nada se edita antes disso, nem "
                 "registro. Ok na conversa não libera: apresente a proposta e espere")


def conferir_escrita(plano: dict, rel: str, arvore: bool = False, pasta: bool = False) -> None:
    """A mesma regra para a edição e para o comando que escreve: protegido, autorizo, registro, escopo do passo."""
    if protegido(rel, plano, arvore):
        bloquear(f"{rel} é protegido: o plano, os planos aprovados, o AGENTS.md, o CLAUDE.md e as travas só o "
                 "responsável muda. Proponha a mudança na conversa.")
    p = passo_ativo(plano)
    exigir_autorizo(p)
    if p is not None and casa(rel, plano.get("sempre_editaveis", [])):
        return  # decisões, histórico, pendências e handoff: em qualquer passo autorizado, sem estar na lista dele
    if p is None or p["estado"] != "planejado":
        bloquear("não há passo ativo em andamento (passo_ativo com estado 'planejado'); nada se edita fora de "
                 "um passo aprovado. Passo implementado, validado ou autorizado só volta a ser editado se o "
                 "responsável o devolver a 'planejado'")
    permitidos = p["arquivos_permitidos"]
    if pasta and any(pad.startswith(rel + "/") for pad in permitidos):
        return  # criar a pasta de um arquivo permitido
    if not casa(rel, [*permitidos, *(pad.removesuffix("/**") for pad in permitidos)]):
        bloquear(f"{rel} está fora do escopo do passo {p['id']} ({', '.join(permitidos)}). "
                 "Escopo novo só com aprovação, no plano.")


def editar() -> None:
    try:
        entrada = entrada_do_hook()
        r = raiz(entrada)
        ti = entrada.get("tool_input") or {}
        caminho = ti.get("file_path") or ti.get("notebook_path") or ti.get("path")
        if not caminho:
            bloquear("edição sem caminho de arquivo; não dá para conferir o escopo")
        conferir_escrita(ler_plano(r), relativo(r, caminho))
    except SystemExit:
        raise
    except Exception as e:
        bloquear(f"trava não conseguiu conferir a edição ({e}); falha fechada")
    sys.exit(0)


def ler_efeitos(r: Path, entrada: dict, plano: dict) -> Efeitos:
    """O que a chamada faz. Terminal: o comando lido. Leitura e busca: só interessa se alcançam o .env.keys."""
    ferramenta, ti = entrada.get("tool_name", ""), entrada.get("tool_input") or {}
    leitor = Leitor(entrada.get("cwd") or str(r), [DESLIGA_HOOKS, *plano.get("comandos_proibidos", [])])
    if ferramenta in ("Read", "Grep", "Glob"):
        campos = ["file_path", "path", "glob", *(["pattern"] if ferramenta == "Glob" else [])]
        leitor.sensivel([Palavra(str(ti.get(c) or ""), dinamica=c in ("glob", "pattern")) for c in campos])
    elif ferramenta.startswith("mcp__"):
        if not MCP_LE.match(ferramenta.split("__")[-1]):
            leitor.e.externos.append(ferramenta)
    else:
        leitor.texto(ti.get("command") or "", ps=ferramenta == "PowerShell")
    return leitor.e


def comando() -> None:
    try:
        entrada = entrada_do_hook()
        r = raiz(entrada)
        plano = ler_plano(r)
        p = passo_ativo(plano)
        e = ler_efeitos(r, entrada, plano)
        if e.chaves or (e.lista_chaves and e.le_indireto):
            bloquear("o arquivo das chaves privadas (.env.keys) não se lê, não se busca e não se cita em comando; se o "
                     "comando alcança a pasta dele, cite os arquivos pelo nome")
        if e.contornos:
            bloquear(f"comando que contorna a trava: {'; '.join(dict.fromkeys(e.contornos))}")
        for caminho, arvore in e.escritas:
            rel = relativo(r, caminho)
            conferir_escrita(plano, rel, arvore, pasta=not arvore)
        for programa, caminho in e.citados:
            rel = relativo(r, caminho)
            if protegido(rel, plano):
                bloquear(f"{rel} é protegido, e {programa} não está entre os comandos de leitura conhecidos")
        if e.incertos:
            exigir_autorizo(p)
            bloquear(f"não dá para saber onde o comando escreve: {'; '.join(dict.fromkeys(e.incertos))}. Escreva o caminho "
                     "por extenso, use a ferramenta de edição ou ponha o código num arquivo do passo")
        for padrao in plano.get("exigem_autorizacao", []):
            publica = next((c for c in e.rodados if re.search(padrao, c)), None)
            if publica and (p is None or p["estado"] != "autorizado"):
                bloquear(f"'{publica}' exige o passo no estado 'autorizado' (hoje: "
                         f"{p['estado'] if p else 'sem passo ativo'}). Testes verdes não autorizam publicar.")
        for padrao in plano.get("exigem_auditoria", []):
            publica = next((c for c in e.rodados if re.search(padrao, c)), None)
            if publica:
                conferida = subprocess.run([sys.executable, str(r / "scripts/auditar.py"), "--conferir"], cwd=r,
                                           capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
                if conferida.returncode != 0:
                    bloquear(f"'{publica}' exige a auditoria aprovada deste commit. {conferida.stderr.strip()[-600:]}")
        if e.externos:
            exigir_autorizo(p)
            soltas = [x for x in e.externos if not casa(x, (p or {}).get("ferramentas_permitidas", []))]
            if soltas:
                bloquear(f"{', '.join(dict.fromkeys(soltas))} age fora do repositório e não está em ferramentas_permitidas "
                         "do passo ativo")
    except SystemExit:
        raise
    except Ilegivel as e:
        bloquear(f"comando que não dá para ler com certeza ({e}); escreva de forma mais simples")
    except Exception as e:
        bloquear(f"trava não conseguiu conferir o comando ({type(e).__name__}: {e}); falha fechada")
    sys.exit(0)


def parar() -> None:
    entrada = entrada_do_hook()
    if entrada.get("stop_hook_active"):
        sys.exit(0)  # já voltou uma vez: deixa parar e não entra em laço
    r = raiz(entrada)
    try:
        plano = ler_plano(r)
    except Exception:
        sys.exit(0)  # sem plano legível a edição já está bloqueada
    cmd = plano.get("verificacao")
    mudou = subprocess.run(["git", "status", "--porcelain"], cwd=r, capture_output=True, text=True, check=False).stdout.strip()
    if not cmd or not mudou:
        sys.exit(0)
    res = subprocess.run(comando_da_verificacao(cmd), cwd=r, capture_output=True, text=True, timeout=600, check=False)
    if res.returncode != 0:
        fim = (res.stdout + res.stderr)[-1500:]
        print(json.dumps({"decision": "block",
                          "reason": f"A verificação '{cmd}' está vermelha. Corrija antes de encerrar.\n{fim}"},
                         ensure_ascii=False))
    sys.exit(0)


def linhas_carregadas(r: Path) -> tuple[int, list[str]]:
    """Linhas que entram em toda sessão: o CLAUDE.md, cada @import dele (recursivo, até 4 saltos, como o Claude
    Code) e as regras de .claude/rules/ sem `paths`. Importar não reduz o custo: carrega junto."""
    vistos, total, faltando = set(), 0, []

    def ler(arq: Path, salto: int) -> None:
        nonlocal total
        if arq in vistos or salto > 4:
            return
        if not arq.is_file():
            faltando.append(arq.relative_to(r).as_posix() if arq.is_relative_to(r) else str(arq))
            return
        vistos.add(arq)
        texto = arq.read_text(encoding="utf-8")
        total += len(texto.splitlines())
        fora_de_codigo = re.sub(r"```.*?```|`[^`]*`", "", texto, flags=re.S)
        for m in re.finditer(r"(?m)(?:^|\s)@([\w./-]+)", fora_de_codigo):
            ler((arq.parent / m.group(1)).resolve(), salto + 1)

    ler((r / "CLAUDE.md").resolve(), 0)
    regras = r / ".claude" / "rules"
    for regra in sorted(regras.rglob("*.md")) if regras.is_dir() else []:
        cabeca = regra.read_text(encoding="utf-8").split("---")
        if not (len(cabeca) > 2 and "paths:" in cabeca[1]):
            total += len(regra.read_text(encoding="utf-8").splitlines())
    return total, faltando


def referencias_quebradas(r: Path) -> list[str]:
    """Todo caminho citado entre crases no mapa do AGENTS.md (tabela "Onde está cada coisa") tem de existir."""
    agentes = r / "AGENTS.md"
    if not agentes.is_file():
        return []
    texto = agentes.read_text(encoding="utf-8")
    i = texto.find("## Onde está cada coisa")
    mapa = texto[i:] if i >= 0 else ""
    citados = re.findall(r"\|\s*`([^`<>*]+)`\s*\|", mapa)
    return [c for c in citados if not (r / c).exists()]


def conferir() -> None:
    r = Path(sys.argv[2] if len(sys.argv) > 2 else os.getcwd()).resolve()
    erros = []
    try:
        plano = ler_plano(r)
        if plano.get("plano") and not (r / plano["plano"]).is_file():
            erros.append(f"{PLANO}: o plano aprovado {plano['plano']} não existe")
        erros += conferir_planos(r, plano)
    except Exception as e:
        erros.append(f"{PLANO}: {e}")
    if not (r / "CLAUDE.md").is_file():
        erros.append("falta o CLAUDE.md")
    elif not (r / "AGENTS.md").is_file():
        erros.append("falta o AGENTS.md (as regras do repositório, para todos os agentes)")
    elif "@AGENTS.md" not in (r / "CLAUDE.md").read_text(encoding="utf-8"):
        erros.append("o CLAUDE.md não importa o AGENTS.md (primeira linha: @AGENTS.md)")
    else:
        n, faltando = linhas_carregadas(r)
        if faltando:
            erros.append(f"import do CLAUDE.md aponta arquivo que não existe: {', '.join(faltando)}")
        if n > LIMITE_CLAUDE_MD:
            erros.append(f"instruções de toda sessão com {n} linhas (limite {LIMITE_CLAUDE_MD}): CLAUDE.md, "
                         "imports e regras sem paths. Histórico, planos e decisões vão para docs/")
        for c in referencias_quebradas(r):
            erros.append(f"o mapa do AGENTS.md aponta {c}, que não existe")
    if erros:
        print("\n".join(erros), file=sys.stderr)
        sys.exit(2)
    print("travas: plano, instruções e referências conferidos")
    sys.exit(0)


# ---- regra 16: perguntar com contexto, corrigir na causa, sem remendo (T3 e T5)

CHAVES_PROPOSTA = ("o_que", "por_que", "verificado", "testado", "impacto")
CHAVES_CAUSA = ("etapa", "fronteira", "rastro")
TIPOS = ("construcao", "correcao", "medicao")
PASTAS_DE_CODIGO = ("app", "src")  # onde o código do chatbot mora; só as que existirem
PASTAS_DE_CASO = ("tests/casos/", "tests/")  # caso novo ou alterado na suíte, onde o erro nasceu
MARCADORES = re.compile(r"\b(TODO|FIXME|HACK|XXX|[Ww]orkaround|[Gg]ambiarra)\b")  # maiúsculas: "todo assunto" não conta
EXCEPT_PASS = re.compile(r"except[^\n:]*:\s*(#[^\n]*)?\n\s*pass\b")


def conferir_proposta(ativo: dict) -> list[str]:
    proposta = ativo.get("proposta") or {}
    vazias = [c for c in CHAVES_PROPOSTA if not str(proposta.get(c, "")).strip()]
    if vazias:
        return [f"passo {ativo['id']}: proposta sem {', '.join(vazias)} (o agente propõe com contexto e espera o sim)"]
    if ativo.get("tipo", "construcao") not in TIPOS:
        return [f"passo {ativo['id']}: tipo '{ativo.get('tipo')}' fora de {TIPOS}"]
    return []


def conferir_autorizacao(ativo: dict) -> list[str]:
    if autorizado(ativo):
        return []
    return [f"passo {ativo['id']}: sem o 'autorizo' do responsável no campo autorizacao"]


def conferir_causa(ativo: dict, staged: list[str]) -> list[str]:
    if ativo.get("tipo") != "correcao":
        return []
    problemas = []
    causa = ativo.get("causa") or {}
    vazias = [c for c in CHAVES_CAUSA if not str(causa.get(c, "")).strip()]
    if vazias:
        problemas.append(f"passo {ativo['id']}: correção sem causa ({', '.join(vazias)}); siga o rastro do turno até a "
                         "etapa onde o erro nasceu")
    so_registro = staged and all(a.replace("\\", "/").startswith(REGISTROS) for a in staged)
    if not so_registro and not any(a.replace("\\", "/").startswith(PASTAS_DE_CASO) for a in staged):
        problemas.append(f"passo {ativo['id']}: correção sem caso novo ou alterado em tests/casos/ ou tests/ "
                         "(erro vira caso antes da correção)")
    return problemas


def conferir_remendo(r: Path) -> list[str]:
    problemas = []
    for pasta in PASTAS_DE_CODIGO:
        for arq in sorted((r / pasta).rglob("*.py")) if (r / pasta).is_dir() else []:
            texto = arq.read_text(encoding="utf-8")
            for n, linha in enumerate(texto.splitlines(), 1):
                achado = MARCADORES.search(linha)
                if achado:
                    problemas.append(f"{arq.relative_to(r).as_posix()}:{n}: marcador de remendo ({achado.group(1)})")
            if EXCEPT_PASS.search(texto):
                problemas.append(f"{arq.relative_to(r).as_posix()}: except que engole erro (except ...: pass)")
    return problemas


def conferir_passo() -> None:
    args = sys.argv[2:]
    staged: list[str] = []
    if "--staged" in args:
        i = args.index("--staged")
        staged = args[i + 1].split() if i + 1 < len(args) else []
        args = args[:i] + args[i + 2:]
    r = Path(args[0] if args else os.getcwd()).resolve()
    try:
        plano = ler_plano(r)
    except (OSError, ValueError) as erro:
        print(f"TRAVA (regra 16): plano ilegível: {erro}", file=sys.stderr)
        sys.exit(2)
    ativo = passo_ativo(plano)
    if ativo is None:
        print("TRAVA (regra 16): sem passo ativo", file=sys.stderr)
        sys.exit(2)
    problemas = conferir_proposta(ativo) + conferir_autorizacao(ativo) + conferir_causa(ativo, staged) + conferir_remendo(r)
    if problemas:
        print("\n".join(f"TRAVA (regra 16): {p}" for p in problemas), file=sys.stderr)
        sys.exit(2)
    print("passo conferido: ok")
    sys.exit(0)


if __name__ == "__main__":
    usos = {"sessao": sessao, "editar": editar, "comando": comando, "parar": parar, "conferir": conferir,
            "conferir-passo": conferir_passo}
    if len(sys.argv) < 2 or sys.argv[1] not in usos:
        bloquear(f"uso: trava.py {'|'.join(usos)}")
    usos[sys.argv[1]]()
