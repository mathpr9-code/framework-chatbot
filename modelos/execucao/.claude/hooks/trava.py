#!/usr/bin/env python3
"""Travas do agente de código (framework, seção 15). Um script, seis usos:

    python .claude/hooks/trava.py sessao     # SessionStart: mostra ao agente o passo ativo
    python .claude/hooks/trava.py editar     # PreToolUse em Edit|Write|MultiEdit|NotebookEdit (T2)
    python .claude/hooks/trava.py comando    # PreToolUse em Bash (T2)
    python .claude/hooks/trava.py parar      # Stop: não deixa encerrar com a verificação vermelha
    python .claude/hooks/trava.py conferir   # CI e pytest: confere o plano e o CLAUDE.md (T4/T5)
    python .claude/hooks/trava.py conferir-passo [raiz] [--staged "a.py b.py"]
                                             # pre-commit e CI (T3/T5, regra 16): proposta do passo, causa e caso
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
              ".github/workflows/*", ".github/workflows/**"]
ESTADOS = ["planejado", "implementado", "validado", "autorizado"]  # os mesmos do framework de IA
LIMITE_CLAUDE_MD = 200  # CLAUDE.md + o que ele importa + regras sem `paths` (tudo carrega na sessão)

# comandos que desligam ou contornam uma trava; valem sempre
COMANDOS_PROIBIDOS = [
    (r"\bgit\s+commit\b[^|;&]*\s(--no-verify|-n)\b", "commit sem passar pelo hook de commit (--no-verify)"),
    (r"\bgit\s+push\b[^|;&]*\s(--force|-f|--force-with-lease)\b", "push forçado reescreve o histórico"),
    (r"\bgit\s+push\b[^|;&]*\s--no-verify\b", "push sem passar pelos hooks"),
    (r"\bcore\.hooksPath\b", "mudar onde o Git procura os hooks desliga a trava de commit"),
    (r"\bdisableAllHooks\b", "desligar os hooks desliga todas as travas"),
    (r"\bgit\s+(reset\s+--hard|clean\s+-[a-z]*f)", "apaga trabalho sem volta"),
]
ESCRITA_NO_SHELL = r"(>|\btee\b|\bsed\s+-i\b|\bmv\b|\bcp\b|\brm\b|\btruncate\b|\bchmod\b|Set-Content|Out-File|Remove-Item|Move-Item|Copy-Item)"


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
            texto = (f"PASSO ATIVO {p['id']} ({p['estado']}): {p['titulo']}\n"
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


def editar() -> None:
    try:
        entrada = entrada_do_hook()
        r = raiz(entrada)
        ti = entrada.get("tool_input") or {}
        caminho = ti.get("file_path") or ti.get("notebook_path") or ti.get("path")
        if not caminho:
            bloquear("edição sem caminho de arquivo; não dá para conferir o escopo")
        rel = relativo(r, caminho)
        if casa(rel, PROTEGIDOS) and not casa(rel, LIVRES):
            bloquear(f"{rel} é protegido: o plano, os planos aprovados, o AGENTS.md, o CLAUDE.md e as travas só o "
                     "responsável muda. "
                     "Proponha a mudança na conversa.")
        plano = ler_plano(r)
        if casa(rel, plano.get("sempre_editaveis", [])):
            sys.exit(0)  # registro de decisão, histórico, pendências e handoff: a qualquer momento
        p = passo_ativo(plano)
        if p is None or p["estado"] != "planejado":
            bloquear("não há passo ativo em andamento (passo_ativo com estado 'planejado'); nada se edita fora de "
                     "um passo aprovado. Passo implementado, validado ou autorizado só volta a ser editado se o "
                     "responsável o devolver a 'planejado'")
        if not casa(rel, p["arquivos_permitidos"]):
            bloquear(f"{rel} está fora do escopo do passo {p['id']} ({', '.join(p['arquivos_permitidos'])}). "
                     "Escopo novo só com aprovação, no plano.")
    except SystemExit:
        raise
    except Exception as e:
        bloquear(f"trava não conseguiu conferir a edição ({e}); falha fechada")
    sys.exit(0)


def comando() -> None:
    try:
        entrada = entrada_do_hook()
        r = raiz(entrada)
        cmd = (entrada.get("tool_input") or {}).get("command", "")
        for padrao, motivo in COMANDOS_PROIBIDOS:
            if re.search(padrao, cmd):
                bloquear(motivo)
        if re.search(ESCRITA_NO_SHELL, cmd):
            for prot in [PLANO, "CLAUDE.md", ".claude", ".githooks", ".github/workflows"]:
                if prot in cmd.replace("\\", "/"):
                    bloquear(f"comando escreve em área protegida ({prot}); só o responsável muda")
        plano = ler_plano(r)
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
    problemas = conferir_proposta(ativo) + conferir_causa(ativo, staged) + conferir_remendo(r)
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
