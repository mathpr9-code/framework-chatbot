#!/usr/bin/env python3
"""T3: travas do Git (framework, seção 15). Ativar uma vez por clone: git config core.hooksPath .githooks

    pre-commit : a verificação do plano verde e só arquivos do passo ativo (mais os protegidos, que só o
                 responsável edita) no commit
    commit-msg : a mensagem cita o passo ativo ("Passo: <id>")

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

R = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip())
PROTEGIDOS = ["docs/plano-ativo.json", "CLAUDE.md", ".claude/**", ".githooks/**", ".github/workflows/**"]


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
                           cwd=R, capture_output=True, text=True).stdout.split()
    fora = [n for n in nomes if not casa(n, ativo["arquivos_permitidos"]) and not casa(n, PROTEGIDOS)]
    if fora:
        falha(f"arquivos fora do passo {ativo['id']}: {', '.join(fora)}")
    cmd = p.get("verificacao")
    if cmd and subprocess.run(comando_da_verificacao(cmd), cwd=R).returncode != 0:
        falha(f"verificação vermelha ({cmd}); commit recusado")


def commit_msg(arquivo: str) -> None:
    _, ativo = plano()
    msg = Path(arquivo).read_text(encoding="utf-8")
    if not re.search(rf"^Passo:\s*{re.escape(str(ativo['id']))}\s*$", msg, re.M):
        falha(f"a mensagem precisa da linha 'Passo: {ativo['id']}' (passo ativo)")


if __name__ == "__main__":
    if sys.argv[1] == "pre-commit":
        pre_commit()
    elif sys.argv[1] == "commit-msg":
        commit_msg(sys.argv[2])
