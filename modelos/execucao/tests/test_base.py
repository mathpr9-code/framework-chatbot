"""Modelo de dados: o que o chatbot responde e o que ele coleta (framework, seção 10.2; decisão de 30/12/2026).

A empresa é fictícia. Os casos leem do banco, pela leitura única; nenhuma resposta está escrita na máquina.
"""
from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

from app.base import (
    ErroDaBase,
    abrir,
    campos_do_assunto,
    conferir_alcance,
    conferir_restricoes,
    gravar,
    ler_base,
    migrar,
    respostas_em_dia,
)

RAIZ = Path(__file__).resolve().parents[1]
MODELO_DO_CLIENTE = RAIZ.parents[1] / "modelos/cliente"  # só existe no repositório do framework
HOJE = date(2026, 12, 30)
CAMPO_PROMPT = """### IA
Ana

### SOBRE A EMPRESA
## Horário
Segunda a sexta, das 8h às 18h.
Dono: gerência | Responsável: recepção | Atualizado: 01/12/2026

## Promoção
Frete grátis acima de R$ 500,00.
Dono: comercial | Responsável: marketing | Atualizado: 01/12/2026 | Vale até: 30/12/2026

## Produtos
Dono: comercial | Responsável: estoque | Atualizado: 10/12/2026
- Trena | TN-100 | R$ 49,90
- Nível | NV-200 | R$ 89,90

## Perguntas frequentes
Dono: gerência | Responsável: recepção | Atualizado: 01/12/2026
P: Vocês entregam?
R: Sim, para todo o Brasil.

## Quem atende o quê
- Comercial: orçamento

### ASSUNTOS
Orçamento → Comercial | termos: orçamento, cotação | pedir: CNPJ, 1002 (opcional) | marcar: 1003 = 77
Defeito → Suporte | termos: quebrou, parou | pedir: CNPJ, pedido

### CAMPOS
1001 = CNPJ
1002
1003: 77, 78
1004 | classificar

### SETORES
2001 Comercial (geral)
2002 Suporte
"""
PERGUNTAS = [{"pergunta": p, "esperado": e} for p, e in (
    ("vcs abrem sabado?", "horario"), ("tem frete gratis?", "promocao"), ("qto ta a trena", "produtos_trena"),
    ("tem o NV-200?", "produtos_nivel"), ("entrega em manaus?", "p_voces_entregam"),
    ("tem estacionamento?", "nenhuma"), ("quem ganhou o jogo", "fora_do_negocio"))]


@pytest.fixture()
def con():
    with abrir() as c:
        migrar(c, RAIZ / "db/migrations")
        gravar(c, 1, 10, ler_base(CAMPO_PROMPT))
        yield c


def alcance(con, perguntas=PERGUNTAS, hoje=HOJE) -> list[str]:
    return conferir_alcance(con, 1, 10, perguntas, hoje)


def com(antes: str, depois: str) -> str:
    assert CAMPO_PROMPT.count(antes) == 1
    return CAMPO_PROMPT.replace(antes, depois)


# ---- a leitura

def test_cada_bloco_pergunta_e_item_vira_uma_resposta_com_dono_e_validade(con):
    respostas = {r.id: r for r in respostas_em_dia(con, 1, 10, HOJE)}
    assert set(respostas) == {"horario", "promocao", "produtos_trena", "produtos_nivel", "p_voces_entregam"}
    trena, promocao = respostas["produtos_trena"], respostas["promocao"]
    assert (trena.titulo, trena.texto) == ("Produtos: Trena", "TN-100 | R$ 49,90")
    assert (trena.dono, trena.responsavel, trena.atualizado_em) == ("comercial", "estoque", "2026-12-10")
    assert promocao.valido_ate == "2026-12-30" and respostas["horario"].valido_ate == ""


def test_resposta_vencida_nao_sai_da_leitura(con):
    assert "promocao" in {r.id for r in respostas_em_dia(con, 1, 10, HOJE)}                       # vale até o fim do dia
    assert "promocao" not in {r.id for r in respostas_em_dia(con, 1, 10, date(2026, 12, 31))}


def test_uma_empresa_nao_le_a_base_da_outra(con):
    gravar(con, 2, 10, ler_base(com("das 8h às 18h", "das 10h às 22h")))
    (horario,) = [r for r in respostas_em_dia(con, 1, 10, HOJE) if r.id == "horario"]
    assert "8h às 18h" in horario.texto


def test_o_que_cada_assunto_coleta_sai_do_banco_na_ordem(con):
    orcamento = campos_do_assunto(con, 1, 10, "Orçamento")
    assert [(c.campo, c.modo, c.obrigatorio, c.opcao) for c in orcamento] == [
        ("1001", "pedir", True, ""), ("1002", "pedir", False, ""), ("1003", "marcar", True, "77")]
    assert [(c.campo, c.destino) for c in campos_do_assunto(con, 1, 10, "Defeito")] == [("1001", "campo"), ("pedido", "nota")]


def test_gravar_de_novo_substitui_a_base_inteira(con):
    gravar(con, 1, 10, ler_base(com("## Promoção\nFrete grátis acima de R$ 500,00.\n", "## Pagamento\nPix e boleto.\n")))
    assert {"pagamento"} == {r.id for r in respostas_em_dia(con, 1, 10, HOJE)} - {"horario", "produtos_trena", "produtos_nivel", "p_voces_entregam"}


def test_base_que_o_banco_recusa_deixa_a_anterior_no_lugar(con):
    ruim = ler_base(com("Vale até: 30/12/2026", "Vale até: 30/11/2026"))                          # vence antes de ser atualizada
    with pytest.raises(sqlite3.IntegrityError):
        gravar(con, 1, 10, ruim)
    assert len(respostas_em_dia(con, 1, 10, HOJE)) == 5


@pytest.mark.parametrize(("antes", "depois", "erro"), [
    ("Vale até: 30/12/2026", "Vale até: 31/02/2027", "data"),
    ("Vale até: 30/12/2026", "Validade: 30/12/2026", "Validade"),
    ("pedir: CNPJ, pedido", "pedir: CNPJ, 9999", "9999"),
    ("pedir: CNPJ, pedido", "pedir: CNPJ, signo", "signo"),
    ("marcar: 1003 = 77", "marcar: 9999 = 77", "9999"),
])
def test_linha_errada_e_recusada_com_o_motivo(antes, depois, erro):
    with pytest.raises(ErroDaBase, match=erro):
        ler_base(com(antes, depois))


# ---- o alcance

def test_base_completa_passa(con):
    assert alcance(con) == []


def test_alcance_acusa_resposta_vencida(con):
    assert alcance(con, hoje=date(2026, 12, 31)) == ["promocao: venceu em 2026-12-30; quem mantém é marketing"]


def test_alcance_acusa_pergunta_sem_resposta_e_resposta_sem_pergunta(con):
    perguntas = [p for p in PERGUNTAS if p["esperado"] != "horario"] + [{"pergunta": "aceita pix?", "esperado": "pagamento"}]
    assert alcance(con, perguntas) == [
        "pergunta 'aceita pix?': a resposta pagamento não existe na base",
        "horario: nenhuma pergunta-ouro chega nesta resposta",
    ]


@pytest.mark.parametrize(("tirar", "falta"), [("Dono: comercial | Responsável: marketing | Atualizado: 01/12/2026 | Vale até: 30/12/2026", "dono, responsável, data"),
                                              ("Responsável: marketing | ", "responsável")])
def test_resposta_sem_dono_funciona_e_o_alcance_acusa(con, tirar, falta):
    """Decisão de 30/11/2026: o bloco sem a linha é respondido, com aviso. O gate não passa sem ela."""
    gravar(con, 1, 10, ler_base(com(tirar, "")))
    assert "promocao" in {r.id for r in respostas_em_dia(con, 1, 10, HOJE)}
    assert alcance(con) == [f"promocao: sem {falta}"]


def test_alcance_acusa_data_no_futuro(con):
    gravar(con, 1, 10, ler_base(com("Atualizado: 10/12/2026", "Atualizado: 10/12/2027")))
    assert alcance(con) == [f"produtos_{i}: atualizada em 2027-12-10, que ainda não chegou" for i in ("trena", "nivel")]


def test_alcance_acusa_a_mesma_informacao_em_dois_lugares(con):
    dono = "Dono: gerência | Responsável: recepção | Atualizado: 02/12/2026"
    gravar(con, 1, 10, ler_base(com("## Quem atende", f"## Horário\nSábado, das 8h às 12h.\n{dono}\n\n## Entrega\nSim, para todo o Brasil.\n{dono}\n\n## Quem atende")))
    perguntas = [*PERGUNTAS, {"pergunta": "sabado abre?", "esperado": "horario_2"}, {"pergunta": "entregam?", "esperado": "entrega"}]
    assert alcance(con, perguntas) == ["horario e horario_2: mesmo título; a informação fica em um lugar só",
                                       "p_voces_entregam e entrega: mesmo texto; a informação fica em um lugar só"]


def test_alcance_acusa_campo_que_ninguem_preenche(con):
    gravar(con, 1, 10, ler_base(com("1004 | classificar", "1004")))
    assert alcance(con) == ["campo 1004: nenhum assunto pede ou marca, e ele não é classificado pela conversa"]


def test_com_um_setor_e_sem_assuntos_todo_campo_e_pedido():
    texto = CAMPO_PROMPT[:CAMPO_PROMPT.index("### ASSUNTOS")] + "### CAMPOS\n1001 = CNPJ\n\n### SETORES\n2001 Comercial\n"
    with abrir() as c:
        migrar(c, RAIZ / "db/migrations")
        gravar(c, 1, 10, ler_base(texto))
        assert alcance(c) == []


# ---- as restrições

def test_o_banco_recusa_dado_invalido(con):
    assert conferir_restricoes(con) == []
    for sql in (
        "INSERT INTO resposta (empresa, chatbot, id, ordem, titulo, texto) VALUES (1, 10, 'horario', 9, 'x', 'y')",          # duplicada
        "INSERT INTO resposta (empresa, chatbot, id, ordem, titulo, texto) VALUES (1, 10, 'x', 9, 'x', '')",                 # vazia
        "INSERT INTO resposta (empresa, chatbot, id, ordem, titulo, texto, dono) VALUES (1, 10, 'x', 9, 'x', 'y', '')",      # dono em branco
        "INSERT INTO resposta (empresa, chatbot, id, ordem, titulo, texto) VALUES (9, 10, 'x', 9, 'x', 'y')",                # chatbot que não existe
        "INSERT INTO campo (empresa, chatbot, id, destino, classificar) VALUES (1, 10, 'x', 'email', FALSE)",                # fora da lista
        "INSERT INTO coleta (empresa, chatbot, assunto_id, campo_id, modo, ordem, obrigatorio) VALUES (1, 10, 'Defeito', '9999', 'pedir', 9, TRUE)",
        "INSERT INTO coleta (empresa, chatbot, assunto_id, campo_id, modo, ordem, obrigatorio) VALUES (1, 10, 'Defeito', '1003', 'marcar', 9, TRUE)",  # sem a opção
    ):
        with pytest.raises(sqlite3.IntegrityError):
            con.execute(sql)


def test_restricoes_acusam_tabela_solta(con):
    con.execute("CREATE TABLE avulsa (nome TEXT, campo_id TEXT)")
    assert conferir_restricoes(con) == ["avulsa: sem chave primária", "avulsa.nome: aceita vazio (falta NOT NULL)",
                                        "avulsa.campo_id: aceita vazio (falta NOT NULL)", "avulsa.campo_id: sem chave estrangeira"]


def test_migracoes_rodam_em_ordem_e_uma_vez_so(tmp_path):
    (tmp_path / "0002_b.sql").write_text("INSERT INTO t VALUES (2);", encoding="utf-8")
    (tmp_path / "0001_a.sql").write_text("CREATE TABLE t (n INTEGER); INSERT INTO t VALUES (1);", encoding="utf-8")
    with abrir() as c:
        assert migrar(c, tmp_path) == ["0001_a.sql", "0002_b.sql"]
        assert migrar(c, tmp_path) == []
        assert [n for (n,) in c.execute("SELECT n FROM t ORDER BY n")] == [1, 2]


# ---- o comando do gate

def comando(pasta: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-m", "app.base", str(pasta), "--hoje", "2026-12-30", *args], cwd=RAIZ,
                          capture_output=True, text=True, encoding="utf-8", check=False)


@pytest.fixture()
def cliente(tmp_path: Path) -> Path:
    (tmp_path / "campo-prompt.txt").write_text(CAMPO_PROMPT, encoding="utf-8")
    (tmp_path / "perguntas-ouro.jsonl").write_text("\n".join(json.dumps(p) for p in PERGUNTAS), encoding="utf-8")
    return tmp_path


def test_comando_grava_o_registro_e_recusa_registro_velho(cliente):
    r = comando(cliente)
    assert r.returncode == 1 and "respostas.yaml" in r.stderr
    assert comando(cliente, "--gravar").returncode == 0
    r = comando(cliente)
    assert r.returncode == 0 and "alcance conferido" in r.stdout
    (cliente / "campo-prompt.txt").write_text(com("das 8h às 18h", "das 9h às 18h"), encoding="utf-8")
    assert comando(cliente).returncode == 1


def test_comando_diz_o_que_falta(cliente):
    (cliente / "perguntas-ouro.jsonl").write_text("", encoding="utf-8")
    r = comando(cliente, "--gravar")
    assert r.returncode == 1 and r.stderr.count("nenhuma pergunta-ouro chega") == 5


@pytest.mark.skipif(not MODELO_DO_CLIENTE.is_dir(), reason="só no repositório do framework")
def test_modelo_do_cliente_passa_no_proprio_gate():
    r = comando(MODELO_DO_CLIENTE)
    assert r.returncode == 0, r.stderr
