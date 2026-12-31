"""Desenha um quadro: o mesmo desenho sai como .excalidraw.json (a fonte) e .png (a prévia do GitHub).

A caixa cresce com o texto dela, medido com as larguras da Helvetica. Ao gravar, o quadro é conferido: texto fora da
caixa ou caixa em cima de outra é erro, e nada é gravado.
"""
from __future__ import annotations

import json
import random
import subprocess
import unicodedata
from html import escape
from pathlib import Path

LINHA = 1.25
MARGEM = 12
SAIDA = Path(__file__).resolve().parents[2] / "diagramas"
_LARGURAS = {
    222: "ijl'|", 278: " !,./:;I[]ft\\", 333: "()-r`·", 355: '"', 389: "*", 500: "cksvxyzJ", 584: "+<>=~{}",
    611: "FTZ", 667: "ABEKPSVXY&", 722: "CDHNRUw", 778: "GOQ", 833: "mM", 889: "%", 944: "W", 1000: "—…→@☐↺",
}
_POR_LETRA = {letra: largura for largura, letras in _LARGURAS.items() for letra in letras}


def largura(texto: str, tamanho: float) -> float:
    return sum(_POR_LETRA.get(unicodedata.normalize("NFD", c)[0], 556) for c in texto) * tamanho / 1000


def quebrar(texto: str, maximo: float, tamanho: float) -> str:
    """Quebra por palavra. A continuação de um item "· " vem recuada."""
    saida = []
    for paragrafo in texto.split("\n"):
        recuo = "  " if paragrafo.startswith("· ") else ""
        linha = ""
        for palavra in paragrafo.split(" "):
            candidata = f"{linha} {palavra}" if linha else palavra
            if linha.strip() and largura(candidata, tamanho) > maximo:
                saida.append(linha)
                linha = recuo + palavra
            else:
                linha = candidata
        saida.append(linha)
    return "\n".join(saida)


class Quadro:
    def __init__(self, nome: str):
        self.nome = nome
        self.elementos: list[dict] = []
        self.svg: list[str] = []
        self.caixas: list[tuple[float, float, float, float, bool, str]] = []
        self.sorteio = random.Random(7)          # o mesmo quadro sai igual a cada vez

    def _elemento(self, tipo: str, x, y, w, h, traco, fundo, espessura=1, tracejado=False) -> dict:
        e = {
            "id": f"{tipo[:3]}-{len(self.elementos) + 1:04d}", "type": tipo, "x": x, "y": y, "width": w, "height": h, "angle": 0,
            "strokeColor": traco, "backgroundColor": fundo, "fillStyle": "solid", "strokeWidth": espessura,
            "strokeStyle": "dashed" if tracejado else "solid", "roughness": 0, "opacity": 100, "groupIds": [], "frameId": None,
            "roundness": None, "seed": self.sorteio.randint(1, 2**31 - 1), "version": 1,
            "versionNonce": self.sorteio.randint(1, 2**31 - 1), "isDeleted": False, "boundElements": [], "updated": 1,
            "link": None, "locked": False,
        }
        self.elementos.append(e)
        return e

    def altura(self, texto: str, w: float, tamanho: float) -> float:
        return len(quebrar(texto, w - 2 * MARGEM, tamanho).split("\n")) * tamanho * LINHA + 2 * MARGEM

    def texto(self, x, y, texto, tamanho=14, cor="#1e1e1e", alinhar="left", caixa: dict | None = None, w=None):
        linhas = texto.split("\n")
        w = w or max(largura(li, tamanho) for li in linhas)
        e = self._elemento("text", x, y, w, len(linhas) * tamanho * LINHA, cor, "transparent")
        e |= {"text": texto, "originalText": texto, "fontSize": tamanho, "fontFamily": 2, "textAlign": alinhar,
              "verticalAlign": "top", "containerId": caixa["id"] if caixa else None, "lineHeight": LINHA, "autoResize": True}
        if caixa:
            caixa["boundElements"].append({"type": "text", "id": e["id"]})
        ancora, px = ("middle", x + w / 2) if alinhar == "center" else ("start", x)
        spans = "".join(f'<tspan x="{px}" y="{y + tamanho * (1 + i * LINHA)}">{escape(li)}</tspan>' for i, li in enumerate(linhas))
        self.svg.append(f'<text font-family="Liberation Sans, Helvetica, Arial" font-size="{tamanho}" fill="{cor}" '
                        f'text-anchor="{ancora}" xml:space="preserve">{spans}</text>')

    def caixa(self, x, y, w, texto="", h=None, tamanho=14, traco="#1e1e1e", fundo="#ffffff", cor="#1e1e1e", alinhar="left",
              espessura=1, tracejado=False, fundo_de_bloco=False) -> float:
        """Desenha a caixa com o texto dentro e devolve o y de baixo. Sem `h`, a altura é a do texto."""
        dentro = quebrar(texto, w - 2 * MARGEM, tamanho) if texto else ""
        do_texto = len(dentro.split("\n")) * tamanho * LINHA
        h = h or do_texto + 2 * MARGEM
        e = self._elemento("rectangle", x, y, w, h, traco, fundo, espessura, tracejado)
        e["roundness"] = {"type": 3}
        tracos = ' stroke-dasharray="8 6"' if tracejado else ""
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fundo}" stroke="{traco}" stroke-width="{espessura}"{tracos}/>')
        self.caixas.append((x, y, w, h, fundo_de_bloco, texto[:40]))
        if texto:
            if do_texto > h - 8 or max(largura(li, tamanho) for li in dentro.split("\n")) > w - 2 * MARGEM + 1:
                raise SystemExit(f"{self.nome}: texto fora da caixa: {texto[:60]!r}")
            centrado = alinhar == "center"
            self.texto(x + MARGEM, y + (h - do_texto) / 2 if centrado else y + MARGEM, dentro, tamanho, cor, alinhar, e, w - 2 * MARGEM)
        return y + h

    def seta(self, pontos, cor="#1e1e1e", espessura=2, tracejado=False):
        x0, y0 = pontos[0]
        rel = [[px - x0, py - y0] for px, py in pontos]
        e = self._elemento("arrow", x0, y0, max(p[0] for p in rel) - min(p[0] for p in rel),
                           max(p[1] for p in rel) - min(p[1] for p in rel), cor, "transparent", espessura, tracejado)
        e |= {"points": rel, "lastCommittedPoint": None, "startBinding": None, "endBinding": None, "startArrowhead": None,
              "endArrowhead": "arrow", "elbowed": False}
        d = " ".join(f"{'L' if i else 'M'}{px},{py}" for i, (px, py) in enumerate(pontos))
        tracos = ' stroke-dasharray="8 6"' if tracejado else ""
        self.svg.append(f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="{espessura}"{tracos} marker-end="url(#p{cor[1:]})"/>')

    def conferir(self) -> None:
        """Nenhuma caixa pega um pedaço de outra: ou está inteira dentro de um fundo de bloco, ou está fora."""
        for i, (x, y, w, h, fundo, nome) in enumerate(self.caixas):
            for x2, y2, w2, h2, _, nome2 in self.caixas[i + 1:]:
                encostam = x < x2 + w2 and x2 < x + w and y < y2 + h2 and y2 < y + h
                dentro = fundo and x <= x2 and y <= y2 and x2 + w2 <= x + w and y2 + h2 <= y + h
                if encostam and not dentro:
                    raise SystemExit(f"{self.nome}: caixas sobrepostas: {nome!r} e {nome2!r}")

    def gravar(self, pasta: Path = SAIDA, previa: bool = True) -> None:
        self.conferir()
        doc = {"type": "excalidraw", "version": 2, "source": "https://github.com/mathpr9-code/framework-chatbot",
               "elements": self.elementos, "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}
        (pasta / f"{self.nome}.excalidraw.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        if not previa:
            return
        w = max(e["x"] + e["width"] for e in self.elementos) + 40
        h = max(e["y"] + e["height"] for e in self.elementos) + 40
        cores = sorted({e["strokeColor"] for e in self.elementos if e["type"] == "arrow"})
        pontas = "".join(f'<marker id="p{c[1:]}" markerWidth="9" markerHeight="9" refX="8" refY="4" orient="auto">'
                         f'<path d="M0,0 L8,4 L0,8" fill="none" stroke="{c}" stroke-width="1.2"/></marker>' for c in cores)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs>{pontas}</defs>'
               f'<rect width="100%" height="100%" fill="#ffffff"/>{"".join(self.svg)}</svg>')
        subprocess.run(["rsvg-convert", "-o", str(pasta / f"{self.nome}.png")], input=svg.encode("utf-8"), check=True)
