"""Cache da fala: pergunta igual, com a mesma informação, não paga uma geração nova (framework, seção 7.2; 30/12/2026).

Fica entre a orientação e o narrador; a leitura, a busca e o Investigar continuam rodando. A regra é uma só: **tudo o que o
narrador recebe está na chave.** Mudou a resposta da base, a pergunta, a persona, o modelo ou qualquer campo da orientação, a
chave muda, e a fala antiga não sai mais. Nada é comparado por semelhança.

    falar(...)                          a fala do turno: do cache ou do narrador
    python -m app.cache turnos.jsonl    o que o cache poupa, ou pouparia antes de ser ligado

A mensagem entra sem acento, maiúscula e pontuação. Aqui as falas ficam em memória; no projeto, a mesma interface fala com o
banco, separada por empresa.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from app.base import normal

PRAZO_S = 24 * 3600                                    # rede de segurança; quem invalida é a chave
PASSOS = {"responder_duvida", "oferecer_ajuda"}        # os outros dependem do cliente, da conversa ou de uma ação
DA_CONVERSA = ("conversa", "nome_do_cliente", "falta", "opcoes", "repetida", "dado")
PESSOAL = re.compile(r"@|(?:\d\D{0,2}){8,}")           # e-mail, CPF, CNPJ, telefone, CEP


@dataclass(frozen=True)
class Fala:
    texto: str
    de: str                                            # "cache" ou "narrador": vai para o registro do turno
    chave: str | None                                  # None: esta fala não se reaproveita
    aprovada: bool


@dataclass
class CacheDeFalas:
    prazo_s: float = PRAZO_S
    _falas: dict[str, tuple[str, float]] = field(default_factory=dict)

    def buscar(self, chave: str, agora: float) -> str | None:
        texto, vence = self._falas.get(chave, (None, agora))
        return texto if agora < vence else None

    def guardar(self, chave: str, texto: str, agora: float) -> None:
        self._falas = {k: v for k, v in self._falas.items() if agora < v[1]}
        self._falas[chave] = (texto, agora + self.prazo_s)


def chave(entrada: dict, *, chatbot: str, versoes: dict[str, str]) -> str | None:
    """`entrada`: tudo o que o narrador recebe no turno. None quando a fala é só desta conversa."""
    passos = entrada.get("passos", [])
    if "responder_duvida" not in passos or set(passos) - PASSOS or any(entrada.get(c) for c in DA_CONVERSA):
        return None
    if PESSOAL.search(entrada["mensagem"]):
        return None
    partes = {"chatbot": chatbot, "versoes": versoes, "entrada": {**entrada, "mensagem": normal(entrada["mensagem"])}}
    return hashlib.sha256(json.dumps(partes, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def falar(cache: CacheDeFalas, entrada: dict, narrar: Callable[[dict], str], aprovar: Callable[[str], bool], *,
          chatbot: str, versoes: dict[str, str], agora: float) -> Fala:
    """`aprovar` é o verificador do narrador (F8). A fala guardada passa por ele de novo; só fala aprovada é guardada."""
    k = chave(entrada, chatbot=chatbot, versoes=versoes)
    guardada = cache.buscar(k, agora) if k else None
    if guardada and aprovar(guardada):
        return Fala(guardada, "cache", k, True)
    texto = narrar(entrada)
    aprovada = aprovar(texto)
    if k and aprovada:
        cache.guardar(k, texto, agora)
    return Fala(texto, "narrador", k, aprovada)


def medir(turnos: list[dict], prazo_s: float = PRAZO_S) -> dict:
    """Do registro do turno: `hora`, `chave_da_fala`, `fala_de` e `custo_da_fala`. Serve antes e depois de ligar o cache."""
    vence: dict[str, float] = {}
    possiveis, pagos = 0, []
    for t in sorted(turnos, key=lambda t: datetime.fromisoformat(t["hora"])):
        k, hora = t["chave_da_fala"], datetime.fromisoformat(t["hora"]).timestamp()
        if k is None:
            continue
        if hora < vence.get(k, hora):
            possiveis += 1
        else:
            vence[k] = hora + prazo_s
        if t["fala_de"] != "cache":
            pagos.append(t["custo_da_fala"])
    n = len(turnos)
    medio = sum(pagos) / len(pagos) if pagos else 0.0
    return {"turnos": n, "com_chave": sum(t["chave_da_fala"] is not None for t in turnos), "acertos": sum(t["fala_de"] == "cache" for t in turnos),
            "acertos_possiveis": possiveis, "custo_por_mil_turnos": sum(t["custo_da_fala"] for t in turnos) / n * 1000,
            "economia_por_mil_turnos": possiveis * medio / n * 1000}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="O que o cache da fala poupa, pelo registro do turno (uma linha JSON por turno).")
    ap.add_argument("turnos", type=Path)
    ap.add_argument("--prazo-horas", type=float, default=PRAZO_S / 3600)
    args = ap.parse_args(argv)
    turnos = [json.loads(x) for x in args.turnos.read_text(encoding="utf-8").splitlines() if x.strip()]
    if not turnos:
        print("nenhum turno no arquivo; nada foi medido", file=sys.stderr)
        return 1
    print(json.dumps(medir(turnos, args.prazo_horas * 3600), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
