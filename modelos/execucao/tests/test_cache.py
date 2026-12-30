"""Cache da fala (framework, seção 7.2; decisão de 30/12/2026): casos CB-032 a CB-041, escritos antes do código."""
from __future__ import annotations

import json
from datetime import date

import pytest

from app import cache as modulo
from app.base import abrir, gravar, ler_base, migrar, respostas_em_dia
from app.cache import CacheDeFalas, chave, falar, medir
from app.investigar import anotar, conduzir, investigar

HOJE = date(2026, 12, 30)
VERSOES = {"modelo": "modelo-a", "prompt": "narrador@7", "persona": "p1"}
SOBRE = """### SOBRE A EMPRESA
## Horário
Segunda a sexta, das 8h às 18h; sábado, das 9h às 13h.
## Garantia
Doze meses em todos os produtos.
"""


def entrada(mensagem: str = "Vocês abrem sábado?", resposta: str = "Sábado, das 9h às 13h.", **campos) -> dict:
    return {"mensagem": mensagem, "passos": ["responder_duvida"], "resposta_da_base": resposta, **campos}


class Narrador:
    def __init__(self) -> None:
        self.chamadas = 0

    def __call__(self, e: dict) -> str:
        self.chamadas += 1
        return f"fala {self.chamadas}: {e['resposta_da_base']}"


@pytest.fixture()
def turno():
    cache, narrador = CacheDeFalas(prazo_s=3600), Narrador()

    def rodar(e: dict, chatbot: str = "1/1", versoes: dict = VERSOES, agora: float = 0.0, aprovar=lambda texto: True):
        return falar(cache, e, narrador, aprovar, chatbot=chatbot, versoes=versoes, agora=agora)
    rodar.narrador = narrador
    return rodar


def test_cb032_mesma_pergunta_de_outro_cliente_reaproveita_a_fala(turno):
    primeira, segunda = turno(entrada()), turno(entrada("voces ABREM sabado"))
    assert (primeira.de, segunda.de) == ("narrador", "cache")
    assert segunda.texto == primeira.texto and turno.narrador.chamadas == 1


def test_cb033_pergunta_diferente_com_a_mesma_resposta_da_base_nao_reaproveita(turno):
    """O bloco responde às duas, mas "Sim, abrimos no sábado" não serve para "qual o horário?" nem para "fecham sábado?"."""
    turno(entrada())
    assert [turno(entrada(m)).de for m in ("Qual o horário?", "Vocês fecham sábado?", "Vocês não abrem sábado?")] == ["narrador"] * 3


def test_cb034_informacao_mudada_na_base_nao_serve_a_fala_antiga(turno):
    """A chave leva o texto da resposta: vale mesmo quando o implantador muda o texto e esquece a data."""
    turno(entrada())
    nova = turno(entrada(resposta="Sábado, das 9h às 15h."))
    assert nova.de == "narrador" and "15h" in nova.texto


@pytest.mark.parametrize("fora", [
    entrada(passos=["responder_duvida", "pedir_confirmacao_transferencia"], falta=["prazo"]),
    entrada(passos=["explicar_de_novo"], repetida=True), entrada(passos=["escolher_opcao"], opcoes=["Centro", "Shopping"]),
    entrada(passos=["transferir"]), entrada(passos=["boas_vindas", "responder_duvida"]), entrada(passos=["oferecer_ajuda"]),
    entrada(passos=["responder_duvida", "pedir_dado"], dado="CPF"), entrada(falta=["prazo"]),
    entrada("meu CPF é 529.982.247-25, vocês abrem sábado?"), entrada("sou o fulano@exemplo.com, abrem sábado?"),
    entrada(nome_do_cliente="Ana"), entrada(conversa=["Cliente: oi"]),
], ids=["parcial", "repetida", "opcao", "transferencia", "boas-vindas", "so oferecer ajuda", "pede dado", "falta", "cpf", "e-mail", "nome", "conversa"])
def test_cb035_fala_que_depende_do_cliente_ou_da_conversa_nao_entra(turno, fora):
    assert [turno(fora).de for _ in range(2)] == ["narrador"] * 2 and turno(fora).chave is None


def test_cb036_chatbot_modelo_prompt_e_persona_separam_as_falas(turno):
    turno(entrada())
    assert turno(entrada(), chatbot="2/1").de == "narrador"             # nunca a fala de outra empresa
    for campo in VERSOES:
        assert turno(entrada(), versoes={**VERSOES, campo: "outro"}).de == "narrador", campo
    assert turno(entrada()).de == "cache"


def test_cb037_campo_novo_na_orientacao_muda_a_chave_sem_ninguem_lembrar(turno):
    turno(entrada())
    assert turno(entrada(fora_do_horario=True)).de == "narrador"


def test_cb038_prazo_vence(turno):
    turno(entrada())
    assert [turno(entrada(), agora=t).de for t in (3599.0, 3600.0)] == ["cache", "narrador"]


def test_cb039_fala_reprovada_nao_e_guardada_nem_servida(turno):
    assert turno(entrada(), aprovar=lambda t: False).aprovada is False
    assert turno(entrada()).de == "narrador"                            # a reprovada não ficou
    refeita = turno(entrada(), aprovar=lambda t: "fala 3" in t)         # o verificador mudou: a guardada passa por ele de novo
    assert refeita.de == "narrador" and refeita.texto.startswith("fala 3")


def test_cb040_com_a_base_e_o_investigar_de_verdade(turno):
    def perguntar(con, ditas):
        base = respostas_em_dia(con, 1, 1, HOJE)
        achado = investigar("vocês abrem sábado?", {"horario": 0.95}, base, ditas, [], 0.80)
        e = {"mensagem": "vocês abrem sábado?", "passos": [conduzir([achado])], "resposta_da_base": achado.respostas[0].texto}
        return turno(e).de, anotar(ditas, [achado])
    with abrir() as con:
        migrar(con)
        gravar(con, 1, 1, ler_base(SOBRE))
        de, ditas = perguntar(con, [])
        assert de == "narrador" and perguntar(con, [])[0] == "cache"    # outro cliente
        assert perguntar(con, ditas)[0] == "narrador"                   # o mesmo cliente repetiu: explica de outro jeito
        gravar(con, 1, 1, ler_base(SOBRE.replace("13h", "15h")))
        assert perguntar(con, [])[0] == "narrador"


def registro(hora: str, k: str | None, de: str = "narrador", custo: float = 0.0002) -> dict:
    return {"hora": f"2026-12-30T{hora}:00-03:00", "chave_da_fala": k, "fala_de": de, "custo_da_fala": 0.0 if de == "cache" else custo}


def test_cb041_medida_diz_o_que_o_cache_pouparia_antes_de_ligar(tmp_path, capsys):
    """Antes de ligar, `fala_de` é sempre narrador; as chaves que se repetem dentro do prazo mostram o acerto possível."""
    turnos = [registro("08:00", "a"), registro("09:00", "a"), registro("09:30", "b"), registro("10:00", None), registro("23:30", "a")]
    m = medir(turnos, prazo_s=3 * 3600)
    assert (m["turnos"], m["com_chave"], m["acertos"], m["acertos_possiveis"]) == (5, 4, 0, 1)
    assert m["economia_por_mil_turnos"] == pytest.approx(0.0002 / 5 * 1000)
    ligado = medir([registro("08:00", "a"), registro("09:00", "a", "cache")], prazo_s=3 * 3600)
    assert (ligado["acertos"], ligado["acertos_possiveis"], ligado["custo_por_mil_turnos"]) == (1, 1, pytest.approx(0.1))
    arquivo = tmp_path / "turnos.jsonl"
    arquivo.write_text("\n".join(json.dumps(t) for t in turnos), encoding="utf-8")
    assert modulo.main([str(arquivo), "--prazo-horas", "3"]) == 0 and json.loads(capsys.readouterr().out)["acertos_possiveis"] == 1
    arquivo.write_text("", encoding="utf-8")
    assert modulo.main([str(arquivo)]) == 1                             # medição sem turno não diz nada


def test_chave_e_estavel_e_nao_mostra_a_pergunta():
    k = chave(entrada(), chatbot="1/1", versoes=VERSOES)
    assert k == chave(dict(reversed(entrada().items())), chatbot="1/1", versoes=VERSOES) and len(k) == 64
