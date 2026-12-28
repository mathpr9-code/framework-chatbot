#!/usr/bin/env python3
"""Travas do agente de código (framework, seção 15). Um script, seis usos:

    python .claude/hooks/trava.py sessao     # SessionStart: mostra ao agente o passo ativo
    python .claude/hooks/trava.py editar     # PreToolUse em Edit|Write|MultiEdit|NotebookEdit (T2)
    python .claude/hooks/trava.py comando    # PreToolUse em Bash (T2): o que o comando escreve passa pela mesma regra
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


def comando_da_verificacao(cmd: str) -> list[str]:
    """A verificação do plano roda sem shell (Bandit B602): o comando vira lista, e `python` vira o Python atual."""
    partes = shlex.split(cmd, posix=os.name != "nt")
    if partes and partes[0] in ("python", "python3", "py"):
        partes[0] = sys.executable
    return partes

PLANO = "docs/plano-ativo.json"
# o que só o humano muda: o plano, as travas e as regras do agente
LIVRES = ["docs/plans/handoff.md"]  # dentro de docs/plans/, mas é o agente quem atualiza ao fim da sessão
PROTEGIDOS = [PLANO, "CLAUDE.md", "AGENTS.md", "docs/plans/*", "docs/plans/**", ".claude/*", ".claude/**", ".githooks/*", ".githooks/**",
              ".github/workflows/*", ".github/workflows/**", ".git/*", ".git/**"]
ESTADOS = ["planejado", "implementado", "validado", "autorizado"]  # os mesmos do framework de IA
LIMITE_CLAUDE_MD = 200  # CLAUDE.md + o que ele importa + regras sem `paths` (tudo carrega na sessão)

# comandos que desligam ou contornam uma trava; valem sempre
COMANDOS_PROIBIDOS = [
    (r"\bgit\b[^|;&]*\scommit\b[^|;&]*\s(--no-verify|-[a-zA-Z]*n[a-zA-Z]*)(?=\s|$)", "commit sem passar pelo hook de commit (--no-verify)"),
    (r"\.env\.keys\b", "o arquivo das chaves privadas não se lê nem se toca"),
    (r"\bgit\b[^|;&]*\spush\b[^|;&]*\s(--force|-f|--force-with-lease)\b", "push forçado reescreve o histórico"),
    (r"\bgit\s+push\b[^|;&]*\s--no-verify\b", "push sem passar pelos hooks"),
    (r"\bcore\.hooksPath\b", "mudar onde o Git procura os hooks desliga a trava de commit"),
    (r"\bdisableAllHooks\b", "desligar os hooks desliga todas as travas"),
    (r"\bgit\s+(reset\s+--hard|clean\s+-[a-z]*f)", "apaga trabalho sem volta"),
]
# programas que escrevem nos arquivos dos argumentos
ESCREVEM = {"tee", "cp", "mv", "rm", "rmdir", "touch", "truncate", "mkdir", "chmod", "ln", "install", "dd", "unlink",
            "set-content", "add-content", "out-file", "new-item", "remove-item", "move-item", "copy-item"}
PREFIXOS = {"sudo", "env", "xargs", "time", "nohup", "command", "-exec", "do", "then", "else", "!", "{"}
SHELLS = {"bash", "sh", "zsh", "powershell", "pwsh", "eval"}
INTERPRETES = {"python", "python3", "py", "node", "perl", "ruby"}
SINAL_DE_ESCRITA = re.compile(r"write|open\([^)]*,\s*(mode\s*=\s*)?['\"][^'\"]*[wax+]|unlink|remove|rename|replace\(|rmtree|"
                              r"mkdir|touch|shutil|subprocess|system|appendFile|>")
HEREDOC = re.compile(r"<<-?[ \t]*(['\"]?)(\w+)\1([^\n]*)\n(.*?)(?:\n[ \t]*\2(?=\s|\)|$)|\Z)", re.S)
DESTINO_LIVRE = {"/dev/null", "/dev/stdout", "/dev/stderr"}
DESCONHECIDO = "?"  # escreve, mas o alvo não dá para ler no comando: bloqueia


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


def casa(rel: str, padroes: list[str]) -> bool:
    return any(fnmatch.fnmatch(rel, pad) for pad in padroes)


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
                      "avise o responsável e proponha sincronizar (git stash, git pull, git stash pop). Regras, "
                      "plano e decisões do GitHub podem ser mais novos que os daqui.")
    if frente:
        avisos.append(f"SINCRONIA: o local tem {frente} commit(s) que não estão no GitHub; a outra sessão não os vê. "
                      "Proponha ao responsável enviar (git push), com o ok dele.")
    return "\n".join(avisos)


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
            texto = (f"{aviso_sim}PASSO ATIVO {p['id']} ({p['estado']}): {p['titulo']}\n"
                     f"Arquivos permitidos: {', '.join(p['arquivos_permitidos'])}\n"
                     f"Critério de pronto: {p['criterio']}\nEvidência exigida: {p['evidencia']}\n"
                     "Fora destes arquivos, as edições são bloqueadas. O plano, o AGENTS.md, o CLAUDE.md e as "
                     "travas só o responsável muda. Terminou: mostre a evidência e pare; quem muda o estado é o responsável.")
    except Exception as e:  # sessão só informa; não bloqueia a abertura
        texto = f"ATENÇÃO: {PLANO} ilegível ({e}). As edições ficarão bloqueadas até o plano ser corrigido."
    try:
        aviso = sincronia(raiz({}))
    except Exception:
        aviso = ""
    if aviso:
        texto = aviso + "\n\n" + texto
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": texto}},
                     ensure_ascii=False))
    sys.exit(0)


def conferir_escrita(r: Path, plano: dict, rel: str, pasta: bool = False) -> None:
    """A mesma regra para a edição e para o comando que escreve: protegido, registro livre, autorizo, escopo do passo."""
    if casa(rel, PROTEGIDOS) and not casa(rel, LIVRES):
        bloquear(f"{rel} é protegido: o plano, os planos aprovados, o AGENTS.md, o CLAUDE.md e as travas só o "
                 "responsável muda. Proponha a mudança na conversa.")
    if casa(rel, plano.get("sempre_editaveis", [])):
        return  # registro de decisão, histórico, pendências e handoff: a qualquer momento, sem autorizo
    p = passo_ativo(plano)
    if p is None or p["estado"] != "planejado":
        bloquear("não há passo ativo em andamento (passo_ativo com estado 'planejado'); nada se edita fora de "
                 "um passo aprovado. Passo implementado, validado ou autorizado só volta a ser editado se o "
                 "responsável o devolver a 'planejado'")
    if not autorizado(p):
        bloquear(f"passo {p['id']} sem o 'autorizo' do responsável no campo autorizacao; nada se edita antes disso. "
                 "Ok na conversa não libera: apresente a proposta e espere")
    permitidos = p["arquivos_permitidos"]
    if pasta and any(pad.startswith(rel + "/") for pad in permitidos):
        return  # criar a pasta de um arquivo permitido
    if not casa(rel, permitidos):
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
        conferir_escrita(r, ler_plano(r), relativo(r, caminho))
    except SystemExit:
        raise
    except Exception as e:
        bloquear(f"trava não conseguiu conferir a edição ({e}); falha fechada")
    sys.exit(0)


def separar(cmd: str) -> list[list[str]]:
    """Comandos simples de uma linha de shell. Texto entre aspas é argumento: `>` numa mensagem de commit não é escrita."""
    lex = shlex.shlex(cmd, posix=True, punctuation_chars="();<>|&\n")
    lex.whitespace, lex.whitespace_split, lex.commenters = " \t\r", True, ""
    comandos: list[list[str]] = [[]]
    for parte in lex:
        if parte and set(parte) <= set("();|&\n") and not re.fullmatch(r"&?>.*", parte):
            comandos.append([])
        else:
            comandos[-1].append(parte)
    return [c for c in comandos if c]


def alvos_do_codigo(codigo: str) -> list[tuple[str, bool]]:
    """Código passado ao interpretador na própria linha: com sinal de escrita, vale todo caminho escrito nele."""
    if not SINAL_DE_ESCRITA.search(codigo):
        return []
    textos = [t for _, t in re.findall(r"(['\"])(.*?)\1", codigo)]
    caminhos = [t for t in textos if re.fullmatch(r"[\w./\\-]*(/[\w.-]+|\.\w{1,6})", t)]
    return [(c, False) for c in caminhos] or [(DESCONHECIDO, False)]


def alvos_de_escrita(cmd: str) -> list[tuple[str, bool]]:
    """(caminho, é criação de pasta) de tudo que o comando escreve. Vazio: o comando só lê."""
    alvos: list[tuple[str, bool]] = []

    def corpo(m: re.Match) -> str:
        antes = cmd[cmd.rfind("\n", 0, m.start()) + 1:m.start()]
        programas = {Path(p).name.lower() for p in re.findall(r"[\w./-]+", antes)}
        if programas & INTERPRETES:
            alvos.extend(alvos_do_codigo(m.group(4)))
        elif programas & SHELLS:
            alvos.extend(alvos_de_escrita(m.group(4)))
        return m.group(3) + "\n"

    linha = HEREDOC.sub(corpo, cmd).replace("\\\n", " ")
    for dentro in re.findall(r"\$\(([^()]*)\)|`([^`]*)`", linha):
        alvos.extend(alvos_de_escrita(dentro[0] or dentro[1]))
    base = ""
    for partes in separar(linha):
        args: list[str] = []
        i = 0
        while i < len(partes):  # redirecionamentos saem dos argumentos
            if ">" in partes[i] and set(partes[i]) <= set("<>&|"):
                destino = partes[i + 1] if i + 1 < len(partes) else DESCONHECIDO
                if not (partes[i].endswith("&") and re.fullmatch(r"\d|-", destino)) and destino not in DESTINO_LIVRE:
                    alvos.append((base + destino if not destino.startswith("/") else destino, False))
                i += 2
            else:
                args.append(partes[i])
                i += 1
        if "find" in args and "-delete" in args:
            alvos.append((base + args[args.index("find") + 1], False))
        inicio = 0
        while inicio < len(args) and (args[inicio] in PREFIXOS or re.fullmatch(r"\w+=.*", args[inicio])):
            inicio += 1
        for k in [inicio] + [k + 1 for k, a in enumerate(args) if a in ("xargs", "-exec")]:
            novos = alvos_do_programa(args[k:], por_xargs="xargs" in args[:k])
            alvos.extend((base + c if base and not c.startswith("/") and c != DESCONHECIDO else c, d) for c, d in novos)
        if args[inicio:inicio + 1] == ["cd"]:
            base = (args[inicio + 1].rstrip("/") + "/") if args[inicio + 1].startswith("/") else base + args[inicio + 1] + "/"
    return alvos


def alvos_do_programa(args: list[str], por_xargs: bool) -> list[tuple[str, bool]]:
    if not args:
        return []
    nome = Path(args[0]).name.lower().removesuffix(".exe")
    soltos = [a for a in args[1:] if not a.startswith("-")]
    if nome in SHELLS:
        if nome == "eval":
            return alvos_de_escrita(" ".join(args[1:]))
        tem_codigo = any(re.fullmatch(r"-(\w*c|Command)", a, re.I) for a in args[1:])
        return alvos_de_escrita(" ".join(soltos).replace("\\", "/")) if tem_codigo else []
    if nome in INTERPRETES or re.fullmatch(r"python3\.\d+", nome):
        em_linha = [i for i, a in enumerate(args[1:], 1) if re.fullmatch(r"-\w*[ceE]|--eval", a)]
        if "-m" in args[1:2] or not em_linha:
            return []
        return alvos_do_codigo(" ".join(args[em_linha[0] + 1:]))
    if nome == "git" and soltos and (soltos[0] in ("rm", "mv", "restore") or (soltos[0] == "checkout" and "--" in args)):
        if "--cached" in args or "--staged" in args:
            return []
        return [(a, False) for a in (args[args.index("--") + 1:] if "--" in args else soltos[1:])]
    if nome == "sed" and any(re.match(r"-\w*i|--in-place", a) for a in args[1:]):
        soltos = soltos if any(a in ("-e", "-f") for a in args) else soltos[1:]
    elif nome in ("cp", "copy-item", "install", "ln"):
        soltos = soltos[-1:]  # a origem só é lida
    elif nome == "dd":
        soltos = [a[3:] for a in soltos if a.startswith("of=")]
    elif nome == "chmod":
        soltos = soltos[1:]
    elif nome not in ESCREVEM:
        return []
    if por_xargs or not soltos:
        return [(DESCONHECIDO, False)]
    return [(a, nome == "mkdir") for a in soltos]


def comando() -> None:
    try:
        entrada = entrada_do_hook()
        r = raiz(entrada)
        cmd = (entrada.get("tool_input") or {}).get("command", "")
        for padrao, motivo in COMANDOS_PROIBIDOS:
            if re.search(padrao, cmd):
                bloquear(motivo)
        plano = ler_plano(r)
        for alvo, pasta in alvos_de_escrita(cmd):
            if alvo == DESCONHECIDO or re.search(r"[$`{]", alvo):
                bloquear(f"o comando escreve num alvo que não dá para conferir ({alvo}); escreva o caminho do arquivo por "
                         "extenso ou use a ferramenta de edição")
            for caminho in sorted(r.glob(alvo)) if re.search(r"[*?\[]", alvo) and not alvo.startswith("/") else [alvo]:
                conferir_escrita(r, plano, relativo(r, str(caminho)), pasta)
        p = passo_ativo(plano)
        for padrao in plano.get("exigem_autorizacao", []):
            if re.search(padrao, cmd) and (p is None or p["estado"] != "autorizado"):
                bloquear(f"'{cmd}' exige o passo no estado 'autorizado' (hoje: "
                         f"{p['estado'] if p else 'sem passo ativo'}). Testes verdes não autorizam publicar.")
    except SystemExit:
        raise
    except Exception as e:
        bloquear(f"trava não conseguiu conferir o comando ({e}); falha fechada")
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


def conferir_autorizacao(plano: dict, ativo: dict, staged: list[str]) -> list[str]:
    livres = plano.get("sempre_editaveis", []) + PROTEGIDOS  # registro do agente e o que só o responsável edita
    if autorizado(ativo) or (staged and all(casa(a, livres) for a in staged)):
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
    if not any(a.replace("\\", "/").startswith(PASTAS_DE_CASO) for a in staged):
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
    problemas = conferir_proposta(ativo) + conferir_autorizacao(plano, ativo, staged) + conferir_causa(ativo, staged) + conferir_remendo(r)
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
