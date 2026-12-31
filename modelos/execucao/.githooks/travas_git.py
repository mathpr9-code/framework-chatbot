#!/usr/bin/env python3
"""T3: travas do Git (framework, seção 15). Ativar uma vez por clone: git config core.hooksPath .githooks

    pre-commit : a verificação do plano verde e só arquivos do passo ativo (mais os protegidos, que só o
                 responsável edita) no commit; ruff limpo; regra 16 conferida (trava.py conferir-passo: proposta
                 do passo, causa e caso na correção, nenhum remendo no código)
    commit-msg : a mensagem cita o passo ativo ("Passo: <id>") e a co-autoria é do próprio autor: uma linha
                 "Co-Authored-By: <autor> <email do autor>", nenhuma outra, sem link de sessão nem assinatura de
                 ferramenta (regra de commits do framework, 09/12/2026)

Sozinho, o hook do Git se contorna com --no-verify: por isso a T2 barra --no-verify e a T5 (CI) repete a conferência.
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

R = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=False).stdout.strip())
PROTEGIDOS = ["docs/plano-ativo.json", "CLAUDE.md", "AGENTS.md", "docs/plans/**", ".claude/**", ".githooks/**",
              ".github/workflows/**", "scripts/conferir_arvore.py",
              "docs/framework/**", "scripts/trazer_framework.py", "scripts/auditar.py",
              "docs/auditorias/**"]
RODADAS = ["docs/evals/rodadas/**"]  # gravadas pelo replay e pelas medições: entram no commit de qualquer passo


def falha(motivo: str) -> None:
    print(f"TRAVA (git): {motivo}", file=sys.stderr)
    sys.exit(1)  # no Git, qualquer código diferente de 0 recusa o commit


def plano() -> tuple[dict, dict]:
    try:
        p = json.loads((R / "docs/plano-ativo.json").read_text(encoding="utf-8"))
        ativo = next(x for x in p["passos"] if x["id"] == p["passo_ativo"])
        return p, ativo
    except Exception as e:
        falha(f"docs/plano-ativo.json ilegível ou sem passo ativo ({e})")


def casa(rel: str, padroes: list[str]) -> bool:
    return any(fnmatch.fnmatch(rel, pad) for pad in padroes)


def pre_commit() -> None:
    p, ativo = plano()
    nomes = subprocess.run(["git", "diff", "--cached", "--name-only", "--diff-filter=ACMRD"],
                           cwd=R, capture_output=True, text=True, check=False).stdout.split()
    livres = ativo["arquivos_permitidos"] + p.get("sempre_editaveis", []) + RODADAS
    fora = [n for n in nomes if not casa(n, livres) and not casa(n, PROTEGIDOS)]
    if fora:
        falha(f"arquivos fora do passo {ativo['id']}: {', '.join(fora)}")
    cmd = p.get("verificacao")
    # O Git passa ao gancho GIT_INDEX_FILE e GIT_DIR; com elas, um teste que usa Git mexeria no índice deste commit.
    sem_git = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    if cmd and subprocess.run(comando_da_verificacao(cmd), cwd=R, env=sem_git, check=False).returncode != 0:
        falha(f"verificação vermelha ({cmd}); commit recusado")
    pastas = [d for d in ("app", "src", "scripts", "tests", ".claude/hooks", ".githooks") if (R / d).is_dir()]
    try:
        lint = subprocess.run([sys.executable, "-m", "ruff", "check", "--quiet", *pastas], cwd=R, check=False)
    except OSError as erro:
        falha(f"ruff não rodou ({erro}); instale o requirements.txt")
    if lint.returncode != 0:
        falha("ruff encontrou problema; código limpo é regra (16). Rode: python -m ruff check")
    regra16 = subprocess.run([sys.executable, str(R / ".claude/hooks/trava.py"), "conferir-passo", str(R),
                              "--staged", " ".join(nomes)], cwd=R, check=False)
    if regra16.returncode != 0:
        falha("passo sem proposta ou sem autorizo, correção sem causa ou sem caso, ou remendo no código (regra 16)")


def commit_msg(arquivo: str) -> None:
    _, ativo = plano()
    msg = Path(arquivo).read_text(encoding="utf-8")
    if not re.search(rf"^Passo:\s*{re.escape(str(ativo['id']))}\s*$", msg, re.M):
        falha(f"a mensagem precisa da linha 'Passo: {ativo['id']}' (passo ativo)")
    autor = identidade()
    coautores = re.findall(r"^Co-Authored-By:\s*(.+?)\s*$", msg, re.M | re.I)
    if coautores != [autor]:
        falha(f"a co-autoria é do próprio autor: uma linha só, 'Co-Authored-By: {autor}' "
              f"(encontrado: {coautores or 'nenhuma'})")
    for marca in ("Claude-Session:", "Generated with", "noreply@anthropic.com"):
        if marca.lower() in msg.lower():
            falha(f"a mensagem não leva link de sessão nem assinatura de ferramenta ('{marca}')")


def identidade() -> str:
    """Nome e e-mail do autor do commit: as variáveis do Git, se definidas, senão o git config."""
    def cfg(chave: str) -> str:
        return subprocess.run(["git", "config", chave], cwd=R, capture_output=True, text=True, check=False).stdout.strip()
    nome = os.environ.get("GIT_AUTHOR_NAME") or cfg("user.name")
    email = os.environ.get("GIT_AUTHOR_EMAIL") or cfg("user.email")
    return f"{nome} <{email}>"


if __name__ == "__main__":
    if sys.argv[1] == "pre-commit":
        pre_commit()
    elif sys.argv[1] == "commit-msg":
        commit_msg(sys.argv[2])
