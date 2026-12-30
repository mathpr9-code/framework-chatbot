"""Responder com o que tem (framework, seção 8.4; decisão de 30/12/2026): um caso por situação, CB-009 e CB-017 a CB-031.

Cada caso traz a pergunta, as respostas que a busca trouxe com a nota, e o que o Investigar tem de decidir.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest

from app.base import abrir, conferir_alcance, gravar, ler_base, migrar, respostas_em_dia
from app.investigar import Achado, Dita, anotar, conduzir, investigar

RAIZ = Path(__file__).resolve().parents[1]
HOJE = date(2026, 12, 30)
LIMIAR = 0.80   # resposta_da_base.a_favor, em config/faixas.yaml
DONO = "Dono: gerência | Responsável: recepção | Atualizado: 01/12/2026"
SOBRE = f"""### SOBRE A EMPRESA
## Horário (Centro)
Segunda a sexta, das 8h às 18h.
{DONO}
## Horário (Shopping)
Todos os dias, das 10h às 22h.
{DONO}
## Estacionamento (Centro)
Gratuito para clientes.
{DONO}
## Estacionamento (Shopping)
Gratuito para clientes.
{DONO}
## Produtos
{DONO}
- Trena | TN-100 | R$ 49,90 | 5 metros
- Nível | NV-200 | R$ 89,90
- Escada | ES-300 | 6 degraus
## Instalação (Centro, residencial)
R$ 150,00.
{DONO}
## Instalação (Centro, comercial)
R$ 300,00.
{DONO}
## Instalação (Shopping, residencial)
R$ 180,00.
{DONO}
## Garantia
Doze meses em todos os produtos.
{DONO}
"""
CASOS = [json.loads(c.read_text(encoding="utf-8")) for c in sorted((RAIZ / "tests/casos/investigar").glob("CB-*.json"))]


@pytest.fixture()
def base():
    with abrir() as con:
        migrar(con)
        gravar(con, 1, 1, ler_base(SOBRE))
        yield respostas_em_dia(con, 1, 1, HOJE)


def achar(base, pergunta: str, busca: dict[str, float], ditas=(), ja_disse=()):
    return investigar(pergunta, busca, base, list(ditas), list(ja_disse), LIMIAR)


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_caso(caso, base):
    ditas: list[Dita] = []
    for turno in caso["turnos"]:
        achados = []
        for p in turno["perguntas"]:
            achado = achar(base, p["cliente"], p["busca"], ditas, p["ja_disse"])
            veio = {"desfecho": achado.desfecho, "respostas": [r.id for r in achado.respostas]}
            veio |= {campo: valor for campo in ("falta", "opcoes", "repetida") if (valor := getattr(achado, campo))}
            assert veio == p["esperado"], p["cliente"]
            achados.append(achado)
        assert conduzir(achados, turno.get("assunto_em_andamento", False)) == turno["passo"]
        ditas = anotar(ditas, achados)


def test_terceira_vez_transfere_mesmo_com_assunto_em_andamento():
    """Duas explicações não resolveram: perguntar de novo se pode transferir só alonga (seção 9, regra 3)."""
    assert conduzir([Achado("insistiu")], assunto_em_andamento=True) == "transferir"


def test_codigo_exato_vence_a_nota(base):
    achado = achar(base, "tem o NV-200?", {"produtos_trena": 0.95, "produtos_nivel": 0.60})
    assert [r.id for r in achado.respostas] == ["produtos_nivel"]


def test_opcao_vencida_nao_e_oferecida():
    vence = SOBRE.replace(f"das 10h às 22h.\n{DONO}", f"das 10h às 22h.\n{DONO} | Vale até: 29/12/2026")
    with abrir() as con:
        migrar(con)
        gravar(con, 1, 1, ler_base(vence))
        achado = achar(respostas_em_dia(con, 1, 1, HOJE), "qual o horário?", {"horario_centro": 0.92})
    assert achado.desfecho == "respondida" and achado.opcoes == []


def test_alcance_aceita_opcoes_iguais_e_acusa_opcao_sem_dizer_para_quem():
    """Duas unidades com a mesma resposta precisam das duas linhas; uma linha geral ao lado de uma da unidade confunde."""
    with abrir() as con:
        migrar(con)
        gravar(con, 1, 1, ler_base(SOBRE))
        assert not [p for p in conferir_alcance(con, 1, 1, [], HOJE) if "lugar só" in p or "para quem" in p]
        gravar(con, 1, 1, ler_base(SOBRE.replace("## Horário (Centro)", "## Horário")))
        assert "horario: não diz para quem vale, e horario_shopping diz (escreva entre parênteses no título)" in conferir_alcance(con, 1, 1, [], HOJE)
