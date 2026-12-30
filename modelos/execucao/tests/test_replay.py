"""Replay em lote (framework, anexo 4.4.1 D): conversa fictícia, só para provar o mecanismo. A real fica no projeto."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from scripts import replay

RAIZ = Path(__file__).resolve().parents[1]
EXEMPLO = RAIZ / "tests/casos/replay/exemplo.jsonl"


def nucleo(estado, turno):
    """Núcleo de brinquedo: pede o CPF, transfere quando ele chega e responde pergunta."""
    if turno.get("autor", "cliente") != "cliente":
        return {**(estado or {}), "pediu_cpf": True}, {}
    texto = turno["mensagem"]
    if re.fullmatch(r"[\d.-]+", texto):
        if not (estado or {}).get("pediu_cpf"):
            raise ValueError("CPF sem pergunta aberta")
        return estado, {"movimento": "transfer", "guarda": "T3", "ligacoes": ["Segunda via"]}
    if texto.endswith("?"):
        return estado, {"movimento": "answer", "guarda": "T4", "ligacoes": []}
    return {"assunto": "Segunda via"}, {"movimento": "ask", "guarda": "T5", "ligacoes": ["Segunda via"]}


def linhas() -> list[dict]:
    return [json.loads(x) for x in EXEMPLO.read_text(encoding="utf-8").splitlines()]


def rodar(tmp_path: Path, conteudo: list[dict] | str, nome: str = "x") -> tuple[int, dict]:
    base = tmp_path / f"{nome}.jsonl"
    texto = conteudo if isinstance(conteudo, str) else "\n".join(json.dumps(x, ensure_ascii=False) for x in conteudo)
    base.write_text(texto, encoding="utf-8")
    saida = tmp_path / f"rodadas-{nome}"
    codigo = replay.main([str(base), "--nucleo", "test_replay:nucleo", "--saida", str(saida)])
    (registro,) = saida.glob("*.json")
    return codigo, json.loads(registro.read_text(encoding="utf-8"))


def test_rodada_completa_e_aprovada_e_registrada(tmp_path):
    codigo, r = rodar(tmp_path, linhas())
    assert codigo == 0 and r["aprovado"] is True
    assert (r["tipo"], r["lidos"], r["rodados"], r["pulados"], r["divergencias"]) == ("replay", 4, 3, [], [])
    assert r["comparados"] == {"movimento": 3, "guarda": 2, "ligacoes": 2}      # o registro antigo não tinha guarda
    assert r["base"]["arquivos"] == 1 and len(r["base"]["sha256"]) == 64 and r["commit"] and r["nucleo"] == "test_replay:nucleo"


@pytest.mark.parametrize("campo", ["movimento", "guarda", "ligacoes"])
def test_divergencia_reprova(tmp_path, campo):
    caso = linhas()
    caso[0][campo] = ["Outro"] if campo == "ligacoes" else "outro"
    codigo, r = rodar(tmp_path, caso)
    (d,) = r["divergencias"]
    assert codigo == 1 and r["aprovado"] is False
    assert (d["conversa"], d["turno"], list(d["mudou"])) == ("c1", 1, [campo])


def test_turno_sem_movimento_e_pulado_e_reprova(tmp_path):
    caso = linhas()
    del caso[1]["movimento"]
    codigo, r = rodar(tmp_path, caso)
    assert codigo == 1 and r["aprovado"] is False and r["divergencias"] == [] and r["rodados"] == 2
    assert r["pulados"] == [{"conversa": "c2", "turno": 1, "motivo": "sem o movimento da época"}]


def test_sem_traducao_pula_o_resto_da_conversa(tmp_path):
    """Sem a tradução o turno não roda, e o estado dali em diante não é o da época."""
    caso = linhas()
    del caso[0]["traducao"]
    codigo, r = rodar(tmp_path, caso)
    assert codigo == 1 and r["rodados"] == 1
    assert [(p["conversa"], p["turno"], p["motivo"]) for p in r["pulados"]] == [
        ("c1", 1, "sem a tradução da época"), ("c1", 2, "depois de um turno que não rodou")]


@pytest.mark.parametrize("conteudo", ["", '{"conversa": "c1", "autor": "equipe", "mensagem": "Olá"}'])
def test_rodada_que_nao_compara_nada_reprova(tmp_path, conteudo):
    codigo, r = rodar(tmp_path, conteudo)
    assert codigo == 1 and r["rodados"] == 0 and r["aprovado"] is False


@pytest.mark.parametrize("ruim", ["{quebrada", "[]", '{"mensagem": "oi"}'])
def test_linha_ilegivel_aparece_e_reprova(tmp_path, ruim):
    codigo, r = rodar(tmp_path, EXEMPLO.read_text(encoding="utf-8") + ruim)
    assert codigo == 1 and r["pulados"] == [{"conversa": None, "turno": None, "motivo": "linha 5 de x.jsonl ilegível"}]


def test_recusa_do_nucleo_e_divergencia(tmp_path):
    codigo, r = rodar(tmp_path, [x for x in linhas() if x.get("autor") != "equipe"])
    (d,) = r["divergencias"]
    assert codigo == 1 and d["mudou"]["movimento"] == {"era": "transfer", "agora": "recusado pelo núcleo"}


def test_mensagem_do_cliente_nao_entra_no_registro_nem_na_tela(tmp_path, capsys):
    caso = linhas()
    caso[3]["movimento"] = "ask"
    _, r = rodar(tmp_path, caso)
    assert r["divergencias"] and "529.982.247-25" not in json.dumps(r, ensure_ascii=False) + capsys.readouterr().out


def test_pasta_roda_em_lote_e_rodada_anterior_nao_e_apagada(tmp_path):
    pasta, saida = tmp_path / "conversas", tmp_path / "rodadas"
    pasta.mkdir()
    for n in (1, 2):
        (pasta / f"{n}.jsonl").write_text(EXEMPLO.read_text(encoding="utf-8").replace('"c1"', f'"{n}c1"').replace('"c2"', f'"{n}c2"'), encoding="utf-8")
    for _ in range(2):
        assert replay.main([str(pasta), "--nucleo", "test_replay:nucleo", "--saida", str(saida)]) == 0
    registros = [json.loads(a.read_text(encoding="utf-8")) for a in saida.glob("*.json")]
    assert len(registros) == 2 and all(r["rodados"] == 6 and r["base"]["arquivos"] == 2 for r in registros)
