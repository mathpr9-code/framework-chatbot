"""T4 — traz o framework para dentro do projeto, para consulta, e confere que a cópia não foi mexida (seção 15.8).

Copia do clone do framework-chatbot para docs/framework/ deste projeto: as partes do texto (docs/partes/), os READMEs
dos blocos (blocos/) e os quadros (diagramas/). Grava docs/framework/VERSAO com o commit de origem e a soma do
conteúdo. A cópia é inteira: o que saiu do framework sai daqui também. Ninguém edita a cópia: mudança do framework é
feita no framework-chatbot e trazida de novo.

O framework não carrega em toda sessão: o agente abre a parte do assunto. Quem roda é o responsável, porque
docs/framework/ é protegido pela trava.

Uso: python scripts/trazer_framework.py <pasta do clone do framework-chatbot>
     python scripts/trazer_framework.py --conferir
"""
from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

ORIGENS = (("docs/partes", "*.md", ""), ("blocos", "*.md", "blocos"), ("diagramas", "*.excalidraw.json", "diagramas"))
COMO = "python scripts/trazer_framework.py <pasta do framework-chatbot>"


def _git(pasta: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=pasta, capture_output=True, text=True, encoding="utf-8", check=True).stdout.strip()


def soma(destino: Path) -> str:
    """Soma do conteúdo, igual no Windows e no Linux: o fim de linha não conta."""
    total = hashlib.sha256()
    arquivos = {a.relative_to(destino).as_posix(): a for a in destino.rglob("*") if a.is_file()}
    for nome in sorted(arquivos):
        if nome != "VERSAO":
            total.update(nome.encode() + b"\0" + arquivos[nome].read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return total.hexdigest()


def trazer(origem: Path, projeto: Path) -> int:
    copias = [(a, Path(pasta) / a.name) for de, padrao, pasta in ORIGENS for a in sorted((origem / de).glob(padrao))]
    if not any(para.parent == Path() for _, para in copias):
        raise SystemExit(f"{origem}/docs/partes/ não tem as partes do framework")
    if _git(origem, "status", "--porcelain", "--", *(de for de, _, _ in ORIGENS)):
        raise SystemExit(f"{origem} tem mudança sem commit: a VERSAO apontaria um commit que não é o conteúdo copiado")
    commit = _git(origem, "rev-parse", "HEAD")
    destino = projeto / "docs" / "framework"
    if destino.exists():
        shutil.rmtree(destino)
    for de, para in copias:
        (destino / para).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(de, destino / para)
    (destino / "VERSAO").write_text(
        f"framework-chatbot {commit}\ntrazido em {datetime.now(tz=UTC).date().isoformat()}\nsha256 {soma(destino)}\n", encoding="utf-8")
    return len(copias)


def conferir(projeto: Path) -> list[str]:
    destino, versao = projeto / "docs" / "framework", projeto / "docs" / "framework" / "VERSAO"
    if not destino.exists():
        modelo = len(projeto.parents) > 1 and (projeto.parents[1] / "FRAMEWORK.md").is_file()  # o modelo mora no framework
        return [] if modelo else [f"docs/framework/ não existe: todo projeto traz o framework ({COMO})"]
    texto = versao.read_text(encoding="utf-8") if versao.is_file() else ""
    if not re.search(r"^framework-chatbot [0-9a-f]{40}$", texto, re.MULTILINE):
        return [f"docs/framework/VERSAO não existe ou não traz o commit de origem ({COMO})"]
    if f"sha256 {soma(destino)}" not in texto.splitlines():
        return ["docs/framework/ foi mudado depois de trazido: a cópia não se edita; mude no framework-chatbot e traga de novo"]
    return []


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("origem", type=Path, nargs="?", help="pasta do clone do framework-chatbot")
    ap.add_argument("--conferir", action="store_true", help="só confere a cópia que já está no projeto")
    ap.add_argument("--projeto", type=Path, default=Path(__file__).resolve().parents[1])
    args = ap.parse_args(argv)
    if not args.conferir:
        if args.origem is None:
            ap.error("diga a pasta do clone do framework-chatbot, ou use --conferir")
        print(f"{trazer(args.origem.resolve(), args.projeto)} arquivos em docs/framework/; versão em docs/framework/VERSAO")
        return 0
    problemas = conferir(args.projeto.resolve())
    for p in problemas:
        print(f"T4: {p}", file=sys.stderr)
    if problemas:
        return 1
    print("cópia do framework conferida: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
