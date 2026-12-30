"""Replay em lote: conversas já registradas passam de novo pelo núcleo, fora do ar e sem modelo (framework, 4.4.1 D).

Uso: python scripts/replay.py clientes/<slug>/replay --nucleo app.maquina:replay

- A base é um `.jsonl`, ou uma pasta deles, no formato de `docs/evals/FORMATO.md`. As conversas são do projeto, no
  repositório privado dele; nunca vão para o framework.
- `--nucleo` é uma função do projeto, `(estado, turno) -> (estado, decisão)`. O estado começa em `None`; a decisão traz
  `movimento`, `guarda` e `ligacoes`. Turno que o núcleo recusa sai como `ValueError`.

Toda rodada grava o registro em docs/evals/rodadas/: commit, base, turnos lidos, rodados e pulados, e as divergências.
Turno pulado, divergência ou rodada que não comparou nada reprova (código de saída 1). A mensagem do cliente não vai para o
registro nem para a tela: a conversa e o turno bastam para achá-la na base.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
CAMPOS = ("movimento", "guarda", "ligacoes")   # o que se compara; os dois últimos, quando o registro da época os tem


def ler(arquivos: list[Path]) -> tuple[list[dict], list[dict]]:
    """Os turnos, na ordem, e as linhas que não deu para ler."""
    turnos, ilegiveis = [], []
    for arquivo in arquivos:
        for n, linha in enumerate(arquivo.read_text(encoding="utf-8").splitlines(), 1):
            if not linha.strip():
                continue
            try:
                turno = json.loads(linha)
            except json.JSONDecodeError:
                turno = None
            if isinstance(turno, dict) and {"conversa", "mensagem"} <= turno.keys():
                turnos.append(turno)
            else:
                ilegiveis.append({"conversa": None, "turno": None, "motivo": f"linha {n} de {arquivo.name} ilegível"})
    return turnos, ilegiveis


def rodar(turnos: list[dict], nucleo) -> dict:
    """Passa cada conversa pelo núcleo, na ordem. Nada fica de fora sem aparecer em `pulados`."""
    estados: dict = {}
    interrompidas: set = set()
    contagem: Counter = Counter()
    comparados = dict.fromkeys(CAMPOS, 0)
    pulados, divergencias = [], []
    for t in turnos:
        conversa = t["conversa"]
        do_cliente = t.get("autor", "cliente") == "cliente"
        contagem[conversa] += do_cliente
        onde = {"conversa": conversa, "turno": contagem[conversa]}
        if conversa in interrompidas:
            if do_cliente:
                pulados.append({**onde, "motivo": "depois de um turno que não rodou"})
            continue
        if do_cliente and "traducao" not in t:
            interrompidas.add(conversa)
            pulados.append({**onde, "motivo": "sem a tradução da época"})
            continue
        try:
            estados[conversa], decisao = nucleo(estados.get(conversa), t)
        except ValueError:
            decisao = {"movimento": "recusado pelo núcleo"}
        if not do_cliente:
            continue
        if not t.get("movimento"):
            pulados.append({**onde, "motivo": "sem o movimento da época"})
            continue
        campos = [c for c in CAMPOS if c in t]
        for c in campos:
            comparados[c] += 1
        mudou = {c: {"era": t[c], "agora": decisao.get(c)} for c in campos if t[c] != decisao.get(c)}
        if mudou:
            divergencias.append({**onde, "mudou": mudou})
    return {"rodados": comparados["movimento"], "comparados": comparados, "pulados": pulados, "divergencias": divergencias}


def commit() -> str:
    """O commit que rodou. `+mudancas`: havia código fora do commit, e a rodada não prova aquele commit."""
    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, check=False).stdout.strip()
    return (git("rev-parse", "HEAD") or "sem-git") + ("+mudancas" if git("status", "--porcelain", "--", "app", "config", "scripts") else "")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("base", type=Path, help="arquivo .jsonl ou pasta com vários")
    ap.add_argument("--nucleo", required=True, help="modulo:funcao do projeto")
    ap.add_argument("--saida", type=Path, default=RAIZ / "docs" / "evals" / "rodadas")
    args = ap.parse_args(argv)

    arquivos = sorted(args.base.glob("*.jsonl")) if args.base.is_dir() else [args.base]
    modulo, _, funcao = args.nucleo.partition(":")
    turnos, ilegiveis = ler(arquivos)
    r = rodar(turnos, getattr(importlib.import_module(modulo), funcao))
    r["pulados"] = ilegiveis + r["pulados"]
    aprovado = bool(r["rodados"]) and not r["pulados"] and not r["divergencias"]
    agora = datetime.now().astimezone()
    soma = hashlib.sha256(b"".join(a.name.encode() + b"\0" + a.read_bytes() for a in arquivos)).hexdigest()
    registro = {"tipo": "replay", "data": agora.isoformat(timespec="seconds"), "commit": commit(), "nucleo": args.nucleo,
                "base": {"nome": args.base.name, "arquivos": len(arquivos), "sha256": soma},
                "lidos": len(turnos) + len(ilegiveis), **r, "aprovado": aprovado}
    args.saida.mkdir(parents=True, exist_ok=True)
    destino = args.saida / f"{agora:%Y-%m-%d-%H%M%S-%f}-replay-{args.base.stem}.json"
    destino.write_text(json.dumps(registro, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    print(f"{registro['lidos']} linhas lidas; {r['rodados']} turnos rodados; {len(r['pulados'])} pulados; {len(r['divergencias'])} divergências")
    for d in r["divergencias"]:
        print(f"  {d['conversa']} t{d['turno']}: " + "; ".join(f"{c} era {m['era']}, agora {m['agora']}" for c, m in d["mudou"].items()))
    for p in r["pulados"]:
        print(f"  pulado: {p['conversa'] or '-'} t{p['turno'] or '-'} ({p['motivo']})")
    print(f"rodada {'aprovada' if aprovado else 'REPROVADA'}; registro em {destino}")
    return 0 if aprovado else 1


if __name__ == "__main__":
    raise SystemExit(main())
