"""Gera docs/partes/ e prompts/ a partir do FRAMEWORK.md.

O FRAMEWORK.md é o documento único e a fonte de verdade. As partes e os prompts são gerados: não edite neles.
Edite o FRAMEWORK.md e rode

    python scripts/dividir_framework.py

Com --conferir, nada é escrito: sai com 1 se o que está no repositório não é o que o FRAMEWORK.md gera.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
NOMES = {
    0: "como-usar", 1: "para-que-serve", 2: "chatbot-ou-ia", 3: "principios-e-obrigatorios", 4: "tres-camadas",
    5: "etapas-do-turno", 6: "entrada", 7: "movimentos", 8: "estado-da-conversa", 9: "transferencia",
    10: "informacoes-e-respostas", 11: "core-persona-e-hospitalidade", 12: "etapa-0", 13: "o-que-nao-faz",
    14: "maturidade", 15: "execucao-pelo-agente",
}
AVISO = ("> Parte do [Framework Chatbot](https://github.com/mathpr9-code/framework-chatbot). Gerada do `FRAMEWORK.md`, "
         "o documento único: edite lá, não aqui.\n\n")
PROMPTS = {
    "partida.md": ("### Prompt de partida",
                   "# Prompt de partida\n\nCole no agente de código (ex.: Claude Code), aberto na raiz do repositório do "
                   "serviço, com o material do cliente na pasta. Ele conduz a Etapa 0 inteira, um passo por vez, e para em "
                   "cada saída para aprovação. Origem: `FRAMEWORK.md`, seção 0.\n\n"),
    "descoberta.md": ("### 12.3 Prompt de descoberta",
                      "# Prompt de descoberta (passo 0.3 da Etapa 0)\n\nCole no agente de código com o material do cliente. "
                      "Ele faz uma pergunta por vez (skill `/grill-me`), classifica cada resposta e escreve o `PRODUCT.md` do "
                      "cliente. Origem: `FRAMEWORK.md`, seção 12.3.\n\n"),
}


def secoes(texto: str) -> dict[int, str]:
    """As seções `## N.`, fora de bloco de código. O começo do documento vai com a seção 0."""
    partes: dict[int, list[str]] = {0: []}
    atual, em_codigo = 0, False
    for linha in texto.splitlines(keepends=True):
        if linha.startswith("```"):
            em_codigo = not em_codigo
        titulo = None if em_codigo else re.match(r"## (\d+)\. ", linha)
        if titulo:
            atual = int(titulo.group(1))
            partes.setdefault(atual, [])
        partes[atual].append(linha)
    return {n: "".join(linhas) for n, linhas in partes.items()}


def gerar(texto: str) -> dict[str, str]:
    """Caminho → conteúdo de tudo que sai do FRAMEWORK.md."""
    partes = secoes(texto)
    if set(partes) != set(NOMES):
        raise SystemExit(f"Seções sem nome em NOMES, ou nome sem seção: {sorted(set(partes) ^ set(NOMES))}")
    if "".join(partes[n] for n in sorted(partes)) != texto:
        raise SystemExit("As partes juntas não dão o FRAMEWORK.md: seção fora de ordem")
    saida = {f"docs/partes/{n:02d}-{NOMES[n]}.md": AVISO + corpo for n, corpo in partes.items()}
    for arquivo, (titulo, cabecalho) in PROMPTS.items():
        inicio = texto.index("```txt\n", texto.index(titulo))
        saida[f"prompts/{arquivo}"] = cabecalho + texto[inicio:texto.index("\n```", inicio)] + "\n```\n"
    return saida


def main() -> int:
    esperado = gerar((RAIZ / "FRAMEWORK.md").read_text(encoding="utf-8"))
    existentes = {a.relative_to(RAIZ).as_posix() for pasta in ("docs/partes", "prompts") for a in (RAIZ / pasta).glob("*.md")}
    if "--conferir" in sys.argv[1:]:
        errados = sorted(existentes ^ set(esperado)) + sorted(
            c for c in existentes & set(esperado) if (RAIZ / c).read_text(encoding="utf-8") != esperado[c])
        for c in errados:
            print(f"{c}: não é o que o FRAMEWORK.md gera (python scripts/dividir_framework.py)", file=sys.stderr)
        if not errados:
            print("partes e prompts conferidos: ok")
        return 1 if errados else 0
    for velho in existentes - set(esperado):
        (RAIZ / velho).unlink()
    for caminho, conteudo in esperado.items():
        (RAIZ / caminho).parent.mkdir(parents=True, exist_ok=True)
        (RAIZ / caminho).write_text(conteudo, encoding="utf-8")
    print(f"{len(esperado)} arquivos gerados em docs/partes/ e prompts/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
