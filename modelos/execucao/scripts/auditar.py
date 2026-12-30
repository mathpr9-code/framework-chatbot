"""Auditoria antes do go-live: um comando só (framework, seção 15.3).

Uso: python scripts/auditar.py              roda os itens de ITENS e, com todos verdes, grava docs/auditorias/AAAA-MM-DD-<commit>.json
     python scripts/auditar.py --conferir   não roda nada: diz se o commit atual pode ser publicado

O critério de cada item está em docs/auditorias/CRITERIOS.md. Audita-se um commit, com o requirements.txt instalado. Um item
vermelho e nada é gravado. `--conferir` é a primeira linha do script de deploy: passa só com o passo ativo `autorizado` e a
auditoria aprovada deste commit; depois dela só podem ter mudado os registros e o plano. Só usa a biblioteca padrão e o Git.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import datetime
from fnmatch import fnmatch
from importlib import metadata
from pathlib import Path

PLANO = "docs/plano-ativo.json"
DE_FERRAMENTA = ["docs/auditorias/*.json", "docs/evals/rodadas/*"]     # gravados pela auditoria e pelas rodadas
CODIGO = ["app", "src", "scripts", ".claude/hooks", ".githooks"]
FIXA = re.compile(r"([A-Za-z0-9_.\-]+)(?:\[[^\]]*\])?==([^\s;#]+)")
Resultado = tuple[bool, str]


@dataclass
class Item:
    nome: str
    ok: bool
    detalhe: str


def ler_plano(raiz: Path) -> dict:
    return json.loads((raiz / PLANO).read_text(encoding="utf-8"))


def git(raiz: Path, *args: str) -> list[str]:
    saida = subprocess.run(["git", *args], cwd=raiz, capture_output=True, check=True).stdout.decode("utf-8")
    return [x.strip() for x in saida.split("\0") if x.strip()]


def rodar(raiz: Path, *args: str) -> Resultado:
    """Roda com o mesmo Python. Verde: a última linha. Vermelho: o fim da saída, para saber o que corrigir."""
    r = subprocess.run([sys.executable, *args], cwd=raiz, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    linhas = [x for x in (r.stdout + r.stderr).splitlines() if x.strip()] or ["ok"]
    return r.returncode == 0, linhas[-1] if r.returncode == 0 else "\n    ".join(linhas[-15:])


def versao_instalada(nome: str) -> str | None:
    try:
        return metadata.version(nome)
    except metadata.PackageNotFoundError:
        return None


def fora_do_commit(raiz: Path, livres: list[str]) -> list[str]:
    mudados = {*git(raiz, "ls-files", "-z", "-m", "-d", "-o", "--exclude-standard"), *git(raiz, "diff", "--cached", "--name-only", "--relative", "-z")}
    return sorted(a for a in mudados if not any(fnmatch(a, p) for p in livres))


# ---- os itens

def tudo_no_commit(raiz: Path) -> Resultado:
    fora = fora_do_commit(raiz, DE_FERRAMENTA)
    return not fora, "fora do commit: " + ", ".join(fora[:5]) if fora else "ok"


def bibliotecas(raiz: Path) -> Resultado:
    problemas = []
    for linha in (x.split("#")[0].strip() for x in (raiz / "requirements.txt").read_text(encoding="utf-8").splitlines()):
        fixa = FIXA.match(linha)
        if linha and not fixa:
            problemas.append(f"{linha}: sem versão fixa (use ==)")
        elif fixa and (tem := versao_instalada(fixa[1])) != fixa[2]:
            problemas.append(f"{fixa[1]}: instalada {tem or 'nenhuma'}, requirements.txt pede {fixa[2]}")
    return not problemas, "; ".join(problemas) or "ok"


def passo_ativo(raiz: Path) -> Resultado:
    do_commit = git(raiz, "show", "--name-only", "--relative", "--format=", "-z", "HEAD")     # a correção traz o caso no commit
    return rodar(raiz, ".claude/hooks/trava.py", "conferir-passo", ".", "--staged", " ".join(do_commit))


def alcance(raiz: Path) -> Resultado:
    clientes = sorted(p.parent for p in raiz.glob("clientes/*/campo-prompt.txt"))
    vermelhos = [saida for c in clientes for ok, saida in [rodar(raiz, "-m", "app.base", c.relative_to(raiz).as_posix())] if not ok]
    return not vermelhos, "\n    ".join(vermelhos) or f"{len(clientes)} cliente(s) conferido(s)"


def replay(raiz: Path) -> Resultado:
    plano = ler_plano(raiz)
    if "replay" not in plano:
        return False, f"{PLANO} não diz se há conversas registradas: falta o campo replay (null quando não há)"
    if plano["replay"] is None:
        return True, "o plano declara que não há conversas registradas"
    return rodar(raiz, "scripts/replay.py", plano["replay"]["base"], "--nucleo", plano["replay"]["nucleo"])


ITENS: dict[str, Callable[[Path], Resultado]] = {
    "tudo no commit": tudo_no_commit,
    "bibliotecas": bibliotecas,
    "compatibilidade": lambda r: rodar(r, "-m", "pip", "check"),
    "vulnerabilidades": lambda r: rodar(r, "-m", "pip_audit", "--progress-spinner", "off", "-r", "requirements.txt"),
    "testes": lambda r: rodar(r, "-m", "pytest", "-q"),
    "código limpo": lambda r: rodar(r, "-m", "ruff", "check", "."),
    "segurança do código": lambda r: rodar(r, "-m", "bandit", "-q", "-ll", "-r", *(p for p in CODIGO if (r / p).is_dir())),
    "plano e instruções": lambda r: rodar(r, ".claude/hooks/trava.py", "conferir", "."),
    "passo ativo": passo_ativo,
    "árvore do projeto": lambda r: rodar(r, "scripts/conferir_arvore.py"),
    "alcance da base": alcance,
    "replay": replay,
}


def auditar(raiz: Path) -> list[Item]:
    return [Item(nome, *conferencia(raiz)) for nome, conferencia in ITENS.items()]


def gravar(raiz: Path, itens: list[Item], commit: str) -> Path:
    agora = datetime.now().astimezone()
    destino = raiz / "docs" / "auditorias" / f"{agora:%Y-%m-%d}-{commit[:7]}.json"
    registro = {"commit": commit, "data": agora.isoformat(timespec="seconds"), "python": sys.version.split()[0], "itens": [asdict(i) for i in itens]}
    destino.write_text(json.dumps(registro, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return destino


# ---- go-live

def vale(registro: dict) -> bool:
    itens = registro.get("itens", [])
    return [i["nome"] for i in itens] == list(ITENS) and all(i["ok"] for i in itens)


def conferir(raiz: Path) -> list[str]:
    """O que impede publicar o commit atual. Vazio: pode."""
    plano = ler_plano(raiz)
    livres = [*DE_FERRAMENTA, PLANO, *plano.get("sempre_editaveis", [])]
    problemas = []
    passo = next((p for p in plano["passos"] if p["id"] == plano.get("passo_ativo")), {})
    if passo.get("estado") != "autorizado":
        problemas.append(f"o passo ativo está '{passo.get('estado', 'sem passo')}'; publicar exige 'autorizado', que só o responsável marca")
    if fora := fora_do_commit(raiz, livres):
        problemas.append("há mudança fora do commit, que a auditoria não viu: " + ", ".join(fora[:5]))
    for arquivo in (raiz / "docs" / "auditorias").glob("*.json"):
        registro = json.loads(arquivo.read_text(encoding="utf-8"))
        if not vale(registro) or subprocess.run(["git", "cat-file", "-e", registro["commit"] + "^{commit}"], cwd=raiz, capture_output=True, check=False).returncode:
            continue
        depois = git(raiz, "diff", "--name-only", "--relative", "-z", registro["commit"], "HEAD")
        if all(any(fnmatch(a, p) for p in livres) for a in depois):
            return problemas
    return [*problemas, "nenhuma auditoria aprovada para este commit; rode python scripts/auditar.py"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--conferir", action="store_true", help="só diz se o commit atual pode ser publicado")
    args = ap.parse_args(argv)
    if args.conferir:
        problemas = conferir(args.raiz)
        print("\n".join(f"GO-LIVE RECUSADO: {p}" for p in problemas) or "go-live conferido: ok", file=sys.stderr if problemas else sys.stdout)
        return 1 if problemas else 0
    commit = git(args.raiz, "rev-parse", "HEAD")[0]
    itens = auditar(args.raiz)
    for i in itens:
        print(f"{'ok      ' if i.ok else 'VERMELHO'}  {i.nome}: {i.detalhe}")
    if not all(i.ok for i in itens):
        print("auditoria REPROVADA; nada foi gravado", file=sys.stderr)
        return 1
    print(f"auditoria aprovada; registro em {gravar(args.raiz, itens, commit).relative_to(args.raiz)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
