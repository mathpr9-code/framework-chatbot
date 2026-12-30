"""A base do cliente: o que o chatbot responde e o que ele coleta (framework, seção 10.2; decisão de 30/12/2026).

O implantador escreve uma vez só, no campo de prompt. `ler_base` transforma o texto em linhas, `gravar` troca a base
do chatbot inteira no banco, e a máquina lê sempre pela mesma porta: `respostas_em_dia` e `campos_do_assunto`.
Resposta vencida não sai da leitura; vira lacuna de cobertura e vai para a equipe (seção 8.4).

    python -m app.base clientes/<slug>            teste de alcance, no gate da Etapa 0 e na auditoria
    python -m app.base clientes/<slug> --gravar   o mesmo, gravando antes o respostas.yaml

Aqui a conexão é SQLite, da biblioteca padrão, para a prova rodar sem servidor. No projeto é Postgres: mesmo SQL e
mesmas leituras; mudam quem abre a conexão, o marcador de parâmetro (`%s` no lugar de `?`) e a consulta de
`conferir_restricoes`, que passa a ler o `information_schema`.
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
import unicodedata
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from pathlib import Path

MIGRACOES = Path(__file__).resolve().parents[1] / "db" / "migrations"
SEM_RESPOSTA = {"nenhuma", "fora_do_negocio"}      # o esperado das perguntas-ouro que não têm resposta na base
CATALOGO = {"cnpj", "cpf", "nome", "telefone", "e mail", "email", "cep", "data", "pedido", "texto"}  # seção 4.1
ROTEAMENTO = "quem atende o que"                   # descreve os assuntos; não é resposta
PARA_QUEM = re.compile(r"\s*\(([^()]+)\)\s*$")     # o que faz a mesma pergunta ter mais de uma resposta (seção 8.4)
MARCAS = {"dono": "dono", "responsavel": "responsavel", "atualizado": "atualizado_em", "vale ate": "valido_ate"}
OPCIONAIS = {"resposta": {"dono", "responsavel", "atualizado_em", "valido_ate"}, "campo": {"dado"}, "coleta": {"opcao"}}


class ErroDaBase(ValueError):
    """Linha do campo de prompt que não vira dado. A mensagem diz onde e por quê."""


@dataclass(frozen=True)
class Resposta:
    id: str
    titulo: str
    texto: str
    dono: str = ""
    responsavel: str = ""
    atualizado_em: str = ""
    valido_ate: str = ""              # "" = vale até ser trocada

    @property
    def tema(self) -> str:
        """O título sem o parêntese: "Horário (Centro)" e "Horário (Shopping)" são o mesmo tema."""
        return PARA_QUEM.sub("", self.titulo).strip()

    @property
    def para(self) -> tuple[str, ...]:
        """Para quem ou para quê a resposta vale: "Instalação (Centro, comercial)" -> ("Centro", "comercial")."""
        achado = PARA_QUEM.search(self.titulo)
        return tuple(p.strip() for p in achado.group(1).split(",")) if achado else ()


@dataclass(frozen=True)
class Campo:
    id: str
    dado: str = ""
    destino: str = "campo"            # "nota": dado sem campo personalizado na Desk
    classificar: bool = False


@dataclass(frozen=True)
class Coleta:
    campo: str
    destino: str
    modo: str                         # "pedir" ao cliente ou "marcar" sozinho
    obrigatorio: bool = True
    opcao: str = ""


@dataclass
class Base:
    respostas: list[Resposta] = field(default_factory=list)
    campos: dict[str, Campo] = field(default_factory=dict)
    assuntos: dict[str, tuple[str, list[Coleta]]] = field(default_factory=dict)  # assunto -> (setor, o que coleta)


# ---- do campo de prompt para a base

def normal(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", sem_acento).split())


def _secoes(texto: str) -> dict[str, list[str]]:
    secoes: dict[str, list[str]] = {}
    atual: list[str] = []
    for linha in texto.splitlines():
        titulo = re.match(r"\s*###(?!#)\s*(.+?)\s*$", linha)
        if titulo:
            atual = secoes.setdefault(normal(titulo.group(1)), [])
        else:
            atual.append(linha)
    return secoes


def _data(valor: str, onde: str) -> str:
    try:
        return datetime.strptime(valor, "%d/%m/%Y").date().isoformat()
    except ValueError:
        raise ErroDaBase(f"{onde}: a data {valor!r} não existe (use dd/mm/aaaa)") from None


def _marcas(linha: str, onde: str) -> dict[str, str]:
    """`Dono: … | Responsável: … | Atualizado: dd/mm/aaaa | Vale até: dd/mm/aaaa`"""
    achadas = {}
    for parte in linha.split("|"):
        nome, _, valor = (p.strip() for p in parte.partition(":"))
        chave = MARCAS.get(normal(nome))
        if chave is None:
            raise ErroDaBase(f"{onde}: {nome!r} não existe na linha do dono (use Dono, Responsável, Atualizado, Vale até)")
        if valor:
            achadas[chave] = _data(valor, onde) if chave in ("atualizado_em", "valido_ate") else valor
    return achadas


def _bloco(titulo: str, linhas: list[str]) -> list[tuple[str, str, str, dict[str, str]]]:
    """Um bloco `##` vira (começo do id, título, texto, marcas) para o texto, para cada item e para cada pergunta."""
    marcas: dict[str, str] = {}
    corpo: list[str] = []
    itens: list[tuple[str, str]] = []
    perguntas: list[tuple[str, list[str]]] = []
    for linha in (bruta.strip() for bruta in linhas):
        if re.match(r"dono\s*:", linha, re.IGNORECASE):
            marcas = _marcas(linha, titulo)
        elif item := re.match(r"[-*]\s+([^|]+?)\s*\|\s*(.+)", linha):
            itens.append((item.group(1), item.group(2)))
        elif pergunta := re.match(r"P\s*:\s*(.+)", linha):
            perguntas.append((pergunta.group(1), []))
        elif perguntas and linha:
            perguntas[-1][1].append(re.sub(r"^R\s*:\s*", "", linha))
        elif linha:
            corpo.append(linha)
    saida = []
    if corpo:
        em_lista = any(c.startswith(("- ", "* ")) for c in corpo)
        texto = "; ".join(re.sub(r"^[-*] ", "", c).strip() for c in corpo) if em_lista else " ".join(corpo)
        saida.append((titulo, titulo, texto, marcas))
    saida += [(f"{titulo}: {nome}", f"{titulo}: {nome}", texto, marcas) for nome, texto in itens]
    saida += [(f"p {pergunta}", pergunta, " ".join(resposta), marcas) for pergunta, resposta in perguntas if resposta]
    return saida


def _respostas(linhas: list[str]) -> list[Resposta]:
    blocos: list[tuple[str, list[str]]] = [("Informações", [])]
    for linha in linhas:
        titulo = re.match(r"##\s+(.+?)\s*$", linha)
        if titulo:
            blocos.append((titulo.group(1), []))
        else:
            blocos[-1][1].append(linha)
    respostas: dict[str, Resposta] = {}
    for titulo, corpo in blocos:
        if normal(titulo) == ROTEAMENTO:
            continue
        for semente, nome, texto, marcas in _bloco(titulo, corpo):
            inicio = "p_" if semente.startswith("p ") else ""
            base = inicio + (normal(semente.removeprefix("p ") if inicio else semente).replace(" ", "_")[:40].strip("_") or "resposta")
            ident, n = base, 2
            while ident in respostas:
                ident, n = f"{base}_{n}", n + 1
            respostas[ident] = Resposta(ident, nome, texto, **marcas)
    return list(respostas.values())


def _campos(linhas: list[str]) -> dict[str, Campo]:
    campos = {}
    for linha in filter(None, (bruta.strip() for bruta in linhas)):
        achado = re.match(r"(\d+)\s*(?:=\s*([^:(|]+))?", linha)
        if not achado:
            raise ErroDaBase(f"### CAMPOS: a linha {linha!r} não começa pelo ID do campo")
        campos[achado.group(1)] = Campo(achado.group(1), (achado.group(2) or "").strip(), classificar="classificar" in normal(linha).split())
    return campos


def _coleta(partes: list[str], assunto: str, campos: dict[str, Campo]) -> list[Coleta]:
    coletas = []
    for parte in partes:
        opcao, _, valor = (p.strip() for p in parte.partition(":"))
        if normal(opcao) == "marcar":
            campo, _, marcada = (p.strip() for p in valor.partition("="))
            if campo not in campos:
                raise ErroDaBase(f"{assunto}: marca o campo {campo}, que não está em ### CAMPOS")
            coletas.append(Coleta(campo, "campo", "marcar", opcao=marcada))
        elif normal(opcao) == "pedir":
            for item in filter(None, (i.strip() for i in valor.split(","))):
                nome = re.sub(r"\s*\(opcional\)$", "", item, flags=re.IGNORECASE)
                ligado = nome if nome in campos else next((c.id for c in campos.values() if c.dado and normal(c.dado) == normal(nome)), None)
                if ligado is None:
                    if normal(nome) not in CATALOGO:
                        raise ErroDaBase(f"{assunto}: pede {nome!r}, que não está em ### CAMPOS nem no catálogo de dados")
                    ligado = normal(nome)
                    campos[ligado] = Campo(ligado, nome, destino="nota")
                coletas.append(Coleta(ligado, campos[ligado].destino, "pedir", obrigatorio=nome == item))
    return coletas


def ler_base(campo_prompt: str) -> Base:
    secoes = _secoes(campo_prompt)
    base = Base(_respostas(secoes.get("sobre a empresa", [])), _campos(secoes.get("campos", [])))
    for linha in filter(None, (bruta.strip() for bruta in secoes.get("assuntos", []))):
        assunto, seta, resto = (p.strip() for p in linha.replace("->", "→").partition("→"))
        if not seta:
            raise ErroDaBase(f"### ASSUNTOS: a linha {linha!r} não diz o setor (Assunto → Setor)")
        setor, *partes = (p.strip() for p in resto.split("|"))
        base.assuntos[assunto] = (setor, _coleta(partes, assunto, base.campos))
    return base


def registro(base: Base) -> str:
    """O respostas.yaml do cliente: gerado, para o cliente ler e aprovar. A fonte é o campo-prompt.txt."""
    linhas = ["# Gerado do campo-prompt.txt por `python -m app.base clientes/<slug> --gravar`. Não edite aqui.", "respostas:"]
    for r in base.respostas:
        linhas.append(f"  {r.id}:")
        linhas += [f"    {nome}: {json.dumps(valor, ensure_ascii=False)}" for nome, valor in vars(r).items() if nome != "id" and valor]
    return "\n".join(linhas) + "\n"


# ---- o banco

@contextmanager
def abrir(caminho: str = ":memory:") -> Iterator[sqlite3.Connection]:
    con = sqlite3.connect(caminho)
    con.execute("PRAGMA foreign_keys = ON")        # no SQLite a referência só é cobrada se pedida
    try:
        yield con
    finally:
        con.close()


def migrar(con: sqlite3.Connection, pasta: Path = MIGRACOES) -> list[str]:
    """Aplica cada .sql da pasta, em ordem de nome, uma vez só. Devolve os que aplicou agora."""
    con.execute("CREATE TABLE IF NOT EXISTS migracao (arquivo TEXT NOT NULL PRIMARY KEY, aplicada_em TEXT NOT NULL)")
    feitas = {arquivo for (arquivo,) in con.execute("SELECT arquivo FROM migracao")}
    novas = [arq for arq in sorted(pasta.glob("*.sql")) if arq.name not in feitas]
    for arq in novas:
        con.executescript(arq.read_text(encoding="utf-8"))
        con.execute("INSERT INTO migracao (arquivo, aplicada_em) VALUES (?, ?)", (arq.name, datetime.now(tz=timezone.utc).isoformat()))
    con.commit()
    return [arq.name for arq in novas]


def gravar(con: sqlite3.Connection, empresa: int, chatbot: int, base: Base) -> None:
    """Troca a base do chatbot inteira, numa transação: ou entra tudo, ou fica a anterior."""
    dono = (empresa, chatbot)
    with con:
        con.execute("DELETE FROM coleta WHERE empresa = ? AND chatbot = ?", dono)
        con.execute("DELETE FROM assunto WHERE empresa = ? AND chatbot = ?", dono)
        con.execute("DELETE FROM campo WHERE empresa = ? AND chatbot = ?", dono)
        con.execute("DELETE FROM resposta WHERE empresa = ? AND chatbot = ?", dono)
        con.execute("INSERT INTO chatbot (empresa, chatbot) VALUES (?, ?) ON CONFLICT DO NOTHING", dono)
        con.executemany(
            "INSERT INTO resposta (empresa, chatbot, id, ordem, titulo, texto, dono, responsavel, atualizado_em, valido_ate) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [(*dono, r.id, n, r.titulo, r.texto, r.dono or None, r.responsavel or None, r.atualizado_em or None, r.valido_ate or None)
             for n, r in enumerate(base.respostas, 1)])
        con.executemany("INSERT INTO campo (empresa, chatbot, id, dado, destino, classificar) VALUES (?, ?, ?, ?, ?, ?)",
                        [(*dono, c.id, c.dado or None, c.destino, c.classificar) for c in base.campos.values()])
        con.executemany("INSERT INTO assunto (empresa, chatbot, id, setor) VALUES (?, ?, ?, ?)",
                        [(*dono, assunto, setor) for assunto, (setor, _) in base.assuntos.items()])
        con.executemany(
            "INSERT INTO coleta (empresa, chatbot, assunto_id, campo_id, modo, ordem, obrigatorio, opcao) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            [(*dono, assunto, c.campo, c.modo, n, c.obrigatorio, c.opcao or None)
             for assunto, (_, coletas) in base.assuntos.items() for n, c in enumerate(coletas, 1)])


# ---- a leitura única

def _respostas_do_banco(con: sqlite3.Connection, empresa: int, chatbot: int) -> list[Resposta]:
    linhas = con.execute("SELECT id, titulo, texto, dono, responsavel, atualizado_em, valido_ate FROM leitura_resposta "
                         "WHERE empresa = ? AND chatbot = ? ORDER BY ordem", (empresa, chatbot))
    return [Resposta(*("" if v is None else str(v) for v in linha)) for linha in linhas]


def vencida(r: Resposta, hoje: date) -> bool:
    return bool(r.valido_ate) and r.valido_ate < hoje.isoformat()


def respostas_em_dia(con: sqlite3.Connection, empresa: int, chatbot: int, hoje: date) -> list[Resposta]:
    """Tudo que o chatbot pode dizer hoje. É a única porta: a busca, o Investigar e o narrador partem daqui."""
    return [r for r in _respostas_do_banco(con, empresa, chatbot) if not vencida(r, hoje)]


def campos_do_assunto(con: sqlite3.Connection, empresa: int, chatbot: int, assunto: str) -> list[Coleta]:
    """O que coletar neste assunto, na ordem."""
    linhas = con.execute("SELECT campo_id, destino, modo, obrigatorio, opcao FROM leitura_coleta "
                         "WHERE empresa = ? AND chatbot = ? AND assunto_id = ? ORDER BY ordem", (empresa, chatbot, assunto))
    return [Coleta(campo, destino, modo, bool(obrigatorio), opcao or "") for campo, destino, modo, obrigatorio, opcao in linhas]


# ---- as conferências

def _repetidas(respostas: list[Resposta]) -> list[str]:
    problemas = []
    for o_que in ("titulo", "texto"):
        primeira: dict[str, str] = {}
        for r in respostas:
            valor = normal(getattr(r, o_que))
            if valor in primeira and not (o_que == "texto" and r.para):   # duas unidades podem ter a mesma resposta
                nome = "título" if o_que == "titulo" else o_que
                problemas.append(f"{primeira[valor]} e {r.id}: mesmo {nome}; a informação fica em um lugar só")
            primeira.setdefault(valor, r.id)
    com_opcao = {normal(r.tema): r.id for r in respostas if r.para}
    return problemas + [f"{r.id}: não diz para quem vale, e {com_opcao[normal(r.tema)]} diz (escreva entre parênteses no título)"
                        for r in respostas if not r.para and normal(r.tema) in com_opcao]


def conferir_alcance(con: sqlite3.Connection, empresa: int, chatbot: int, perguntas: list[dict], hoje: date) -> list[str]:
    """Lista vazia: toda pergunta-ouro chega a uma resposta em dia, toda resposta tem caminho e todo campo é preenchido."""
    respostas = _respostas_do_banco(con, empresa, chatbot)
    ids, esperadas = {r.id for r in respostas}, {p["esperado"] for p in perguntas}
    problemas = [f"pergunta {p['pergunta']!r}: a resposta {p['esperado']} não existe na base"
                 for p in perguntas if p["esperado"] not in ids | SEM_RESPOSTA]
    for r in respostas:
        falta = [nome for nome, valor in (("dono", r.dono), ("responsável", r.responsavel), ("data", r.atualizado_em)) if not valor]
        if falta:
            problemas.append(f"{r.id}: sem {', '.join(falta)}")
        if vencida(r, hoje):
            problemas.append(f"{r.id}: venceu em {r.valido_ate}; quem mantém é {r.responsavel or 'ninguém'}")
        if r.atualizado_em > hoje.isoformat():
            problemas.append(f"{r.id}: atualizada em {r.atualizado_em}, que ainda não chegou")
        if r.id not in esperadas:
            problemas.append(f"{r.id}: nenhuma pergunta-ouro chega nesta resposta")
    problemas += _repetidas(respostas)
    sem_caminho = con.execute(
        "SELECT id FROM campo c WHERE empresa = ? AND chatbot = ? AND NOT classificar "
        "AND EXISTS (SELECT 1 FROM assunto a WHERE a.empresa = c.empresa AND a.chatbot = c.chatbot) "  # sem assuntos, todos são pedidos
        "AND NOT EXISTS (SELECT 1 FROM leitura_coleta l WHERE l.empresa = c.empresa AND l.chatbot = c.chatbot AND l.campo_id = c.id) "
        "ORDER BY id", (empresa, chatbot))
    return problemas + [f"campo {c}: nenhum assunto pede ou marca, e ele não é classificado pela conversa" for (c,) in sem_caminho]


def conferir_restricoes(con: sqlite3.Connection) -> list[str]:
    """A validade do dado é do banco: toda tabela tem chave primária, coluna preenchida e referência declarada."""
    problemas = []
    tabelas = "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
    for (tabela,) in con.execute(tabelas).fetchall():
        colunas = con.execute('SELECT name, "notnull", pk FROM pragma_table_info(?) ORDER BY cid', (tabela,)).fetchall()
        referidas = {de for (de,) in con.execute('SELECT "from" FROM pragma_foreign_key_list(?)', (tabela,))}
        if not any(pk for _, _, pk in colunas):
            problemas.append(f"{tabela}: sem chave primária")
        for nome, preenchida, _ in colunas:
            if not preenchida and nome not in OPCIONAIS.get(tabela, ()):
                problemas.append(f"{tabela}.{nome}: aceita vazio (falta NOT NULL)")
            if nome.endswith("_id") and nome not in referidas:
                problemas.append(f"{tabela}.{nome}: sem chave estrangeira")
    return problemas


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Teste de alcance da base de um cliente.")
    ap.add_argument("cliente", type=Path, help="pasta do cliente (clientes/<slug>)")
    ap.add_argument("--gravar", action="store_true", help="grava o respostas.yaml antes de conferir")
    ap.add_argument("--hoje", type=date.fromisoformat, default=None, help="data da conferência (aaaa-mm-dd)")
    args = ap.parse_args(argv)
    try:
        base = ler_base((args.cliente / "campo-prompt.txt").read_text(encoding="utf-8"))
    except ErroDaBase as erro:
        print(erro, file=sys.stderr)
        return 1
    ouro = (args.cliente / "perguntas-ouro.jsonl").read_text(encoding="utf-8").splitlines()
    arquivo = args.cliente / "respostas.yaml"
    if args.gravar:
        arquivo.write_text(registro(base), encoding="utf-8")
    with abrir() as con:
        migrar(con)
        gravar(con, 0, 0, base)
        problemas = conferir_alcance(con, 0, 0, [json.loads(linha) for linha in ouro if linha.strip()], args.hoje or date.today())
    if not arquivo.is_file() or arquivo.read_text(encoding="utf-8") != registro(base):
        problemas.append("respostas.yaml não é o que o campo-prompt.txt gera (rode com --gravar)")
    for p in problemas:
        print(p, file=sys.stderr)
    if problemas:
        return 1
    print(f"alcance conferido: {len(base.respostas)} respostas, {len(base.campos)} campos, {len(ouro)} perguntas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
