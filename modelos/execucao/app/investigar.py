"""O Investigar responde com o que tem (framework, seção 8.4; decisão de 30/12/2026). Só código, sem modelo.

Para cada pergunta do cliente: o que a base tem sobre isto, cruzado com o que ele pediu.

- `respondida`: a base tem o que foi pedido. Se o cliente repetiu a pergunta, `repetida` manda explicar de outro jeito.
- `parcial`: tem uma parte. `falta` diz o que não tem.
- `a_esclarecer`: a resposta muda com algo que o cliente não disse. `opcoes` traz o que a base tem, uma pergunta por vez.
- `sem_resposta`: não tem nada. `insistiu`: terceira vez da mesma pergunta; duas explicações não resolveram.

`conduzir` junta os achados do turno e diz o passo da fala. Nada é dito fora do que está em `respostas`.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from app.base import Resposta, normal

LIMITE = 3                             # quantas respostas um pedido amplo traz; o resto sai quando perguntado
VEZES = 2                              # explicações da mesma pergunta antes de passar para a equipe
# O que o cliente costuma pedir, igual para todo negócio: (como ele pede, como aparece na resposta)
ATRIBUTOS = {
    "preço": (r"preco|valor|custa|custo|quanto", r"r\$|\d+,\d{2}\b|gratis|gratuit|sem custo"),
    "prazo": (r"prazo|demora|quanto tempo|quando chega", r"\b(minuto|hora|dia|semana|mes|mese|ano)s?\b|no mesmo dia"),
    "horário": (r"horario|horas?|abrem?|abert[oa]s?|fecham?", r"\d{1,2} ?h\b|\d{1,2}:\d{2}|\d{1,2}h\d{2}|24 horas"),
    "endereço": (r"endereco|onde fica|onde voces ficam|localizacao", r"\b(rua|avenida|av|rodovia|praca|bairro|cep)\b"),
    "telefone": (r"telefone|fone", r"\d{4}-?\d{4}\b"),
    "garantia": (r"garantia", r"garantia"),
    "pagamento": (r"pagamento|parcelam?|parcelado", r"\bpix\b|cartao|boleto|dinheiro|\d+ ?x\b"),
}
VAZIAS = set(["a", "ao", "aos", "as", "com", "como", "da", "das", "de", "do", "dos", "e", "eh", "em", "entendi", "era", "essa", "esse", "esta", "este", "eu", "explica", "foi", "gostaria", "isso", "ja", "la", "mais", "mas", "me", "mesmo", "muito", "na", "nas", "nao", "no", "nos", "o", "oi", "ola", "os", "ou", "para", "por", "favor", "pra", "qual", "quais", "que", "queria", "quero", "saber", "se", "sobre", "sao", "tem", "voce", "voces", "vcs", "vc", "ta", "to", "um", "uma", "novo", "novamente", "repete", "ai", "fala", "diz", "pode"])
CODIGO = re.compile(r"\b[a-z]+-?\d[\w-]*\b")


@dataclass(frozen=True)
class Dita:
    """Uma pergunta já respondida nesta conversa. Fica no assunto, em `fatos_ditos`."""

    pergunta: tuple[str, ...]
    respostas: tuple[str, ...]
    vezes: int = 1


@dataclass
class Achado:
    desfecho: str
    respostas: list[Resposta] = field(default_factory=list)
    falta: list[str] = field(default_factory=list)
    opcoes: list[str] = field(default_factory=list)
    repetida: bool = False
    dita: Dita | None = None           # o que gravar antes do envio


def _simples(texto: str) -> str:
    """Minúsculas e sem acento, com a pontuação que os números usam."""
    return texto.lower().translate(str.maketrans("áàâãéêíóôõúüç", "aaaaeeiooouuc"))


def _pedidos(texto: str) -> list[str]:
    limpo = normal(texto)
    achados = [nome for nome, (pede, _) in ATRIBUTOS.items() if re.search(rf"\b({pede})\b", limpo)]
    if re.search(r"\bquanto (de|tempo)\b", limpo) or "prazo" in achados:         # "quanto tempo", "demora quanto": não é preço
        achados = [a for a in achados if a != "preço" or re.search(r"preco|valor|cust", limpo)]
    return achados


def _tem(r: Resposta, atributo: str) -> bool:
    pede, aparece = ATRIBUTOS[atributo]
    return bool(re.search(aparece, _simples(r.texto)) or re.search(rf"\b({pede})\b", normal(f"{r.tema} {r.texto}")))


def _palavras(texto: str) -> set[str]:
    """As palavras que dizem do que se fala; os jeitos de pedir a mesma coisa viram uma palavra só."""
    limpo = normal(texto)
    for nome in _pedidos(texto):
        limpo = re.sub(rf"\b({ATRIBUTOS[nome][0]})\b", normal(nome), limpo)
    return {p.removesuffix("s") if len(p) > 3 else p for p in limpo.split()} - VAZIAS


def _do_que_se_fala(palavras: set[str], respostas: list[Resposta]) -> list[Resposta]:
    """A primeira da busca, sempre. Outra só entra se o cliente a citou pelo nome, ou se pediu o bloco inteiro."""
    primeira, *outras = respostas
    bloco, _, item = primeira.tema.partition(": ")
    amplo = bool(item) and bool(palavras) and palavras <= _palavras(bloco)     # "que produtos vocês têm?"

    def citada(r: Resposta) -> bool:
        nome = _palavras(r.tema.rpartition(": ")[2])
        return (bool(nome) and nome <= palavras) or (amplo and r.tema.startswith(f"{bloco}: "))

    return [primeira, *(r for r in outras if citada(r))]


def _opcoes(irmas: list[Resposta], disse: set[str]) -> tuple[list[Resposta], list[str]]:
    """Filtra pelo que o cliente já disse. Se ainda sobra mais de uma resposta diferente, devolve o que perguntar."""
    for posicao in range(max((len(r.para) for r in irmas), default=0)):
        valores = list(dict.fromkeys(r.para[posicao] for r in irmas if len(r.para) > posicao))
        ditos = [v for v in valores if _palavras(v) <= disse]
        if ditos:
            irmas = [r for r in irmas if len(r.para) <= posicao or r.para[posicao] in ditos]
        elif len(valores) > 1 and len({normal(r.texto) for r in irmas}) > 1:
            return [], valores
    return irmas[:1] if len({normal(r.texto) for r in irmas}) == 1 else irmas, []


def investigar(pergunta: str, busca: dict[str, float], base: list[Resposta], ditas: list[Dita], ja_disse: list[str], limiar: float) -> Achado:
    """`busca`: a nota de cada resposta. `base`: tudo que está em dia. `ja_disse`: o que o cliente contou na conversa."""
    palavras, pedidos = _palavras(pergunta), _pedidos(pergunta)
    por_id = {r.id: r for r in base}
    if not palavras and ditas:                                      # "não entendi": é sobre a última resposta
        ultima = ditas[-1]
        return _dizer([por_id[i] for i in ultima.respostas if i in por_id], [], ultima.pergunta, ditas)
    ordenadas = [por_id[i] for i in sorted(busca, key=lambda i: -busca[i]) if i in por_id]
    codigos = set(CODIGO.findall(_simples(pergunta)))
    exatas = [r for r in ordenadas if codigos & set(CODIGO.findall(_simples(f"{r.titulo} {r.texto}")))]
    claras = exatas or [r for r in ordenadas if busca[r.id] >= limiar]
    if not claras:
        return Achado("sem_resposta")
    temas = list(dict.fromkeys(r.tema for r in (exatas or _do_que_se_fala(palavras, claras))))[:LIMITE]
    for atributo in pedidos:                                        # o que falta no bloco pode ter um bloco próprio na base
        if not any(_tem(r, atributo) for r in base if r.tema in temas):
            temas += [r.tema for r in base if _palavras(r.tema) == _palavras(atributo) and r.tema not in temas][:1]
    disse = palavras | _palavras(" ".join(ja_disse))
    escolhidas: list[Resposta] = []
    for tema in temas:
        ficam, opcoes = _opcoes([r for r in base if r.tema == tema], disse)
        if opcoes:                                                  # uma pergunta por vez
            return Achado("a_esclarecer", opcoes=opcoes)
        escolhidas += ficam
    falta = [a for a in pedidos if not any(_tem(r, a) for r in escolhidas)]
    return _dizer(escolhidas, falta, tuple(sorted(palavras)), ditas)


def _dizer(respostas: list[Resposta], falta: list[str], pergunta: tuple[str, ...], ditas: list[Dita]) -> Achado:
    ids = tuple(r.id for r in respostas)
    if not ids:
        return Achado("sem_resposta")
    antes = next((d.vezes for d in ditas if (d.pergunta, d.respostas) == (pergunta, ids)), 0)
    if antes >= VEZES:
        return Achado("insistiu")
    return Achado("parcial" if falta else "respondida", respostas, falta, repetida=antes > 0, dita=Dita(pergunta, ids, antes + 1))


def anotar(ditas: list[Dita], achados: list[Achado]) -> list[Dita]:
    """O que fica gravado como dito, com a última no fim."""
    novas = [a.dita for a in achados if a.dita]
    chaves = {(d.pergunta, d.respostas) for d in novas}
    return [d for d in ditas if (d.pergunta, d.respostas) not in chaves] + novas


def conduzir(achados: list[Achado], assunto_em_andamento: bool = False) -> str:
    """O passo que fecha a fala (seção 7.1). A fala tem no máximo uma pergunta; a de escolha vem antes.

    `assunto_em_andamento`: já havia um assunto aberto de turnos anteriores. A pergunta sem resposta conta então como
    mais uma solicitação da conversa: a IA avisa e pergunta se pode transferir (CB-009).
    """
    if any(a.desfecho == "a_esclarecer" for a in achados):
        return "escolher_opcao"
    if any(a.falta or not a.respostas for a in achados):
        sozinha = len(achados) == 1 and not achados[0].respostas
        insistiu = achados[0].desfecho == "insistiu"
        return "transferir" if sozinha and (insistiu or not assunto_em_andamento) else "pedir_confirmacao_transferencia"
    return "explicar_de_novo" if any(a.repetida for a in achados) else "responder_duvida"
