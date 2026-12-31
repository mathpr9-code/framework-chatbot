"""Gera diagramas/fluxo-chatbot (.excalidraw.json e .png): o fluxo, do webhook às ações, bloco a bloco.

    python scripts/diagramas/fluxo_chatbot.py
"""
from __future__ import annotations

from itertools import pairwise

from quadro import Quadro

X, W, VAO, NO = 40, 450, 70, 390
XS = [X + i * (W + VAO) for i in range(4)]
CODIGO, LLM, VERIFICA = "codigo", "llm", "verifica"
FUNDO = {CODIGO: "#ffffff", LLM: "#e5dbff", VERIFICA: "#ffc078"}
AZUL, VERDE = ("#1971c2", "#d0ebff"), ("#2f9e44", "#d3f9d8")

BLOCOS = [
    ("ENTRADA  (padrão IA e chatbot) · n8n", AZUL, "entrada",
     "Papel: evento da Desk → texto único do turno, com mídia convertida e trava assumida\nEntra: webhook da Desk\nSai: nó Mensagem",
     [("Webhook (Desk)", CODIGO), ("Mensagem com erro? → espera 3 min e recarrega do banco", CODIGO), ("Tipo: texto | áudio | imagem\noutro tipo → resposta padrão (O14)", CODIGO),
      ("Áudio → transcrição\n(gpt-4o-transcribe)", LLM), ("Imagem → visão, JSON estrito\n(Haiku 5.5 ou Gemini 3.5 Flash-Lite)", LLM), ("Sem URL → fallback (pede reenvio)", CODIGO),
      ("Filtra webhook", CODIGO), ("Buffer Redis (20 s, deslizante)", CODIGO), ("Só a última execução segue", CODIGO), ("Trava por ticket (120 s)", CODIGO), ("Consolidar → MENSAGEM", CODIGO)],
     "OBRIGATÓRIOS (seção 3.1)\nO14 toda mensagem tem resposta: tipo não suportado com resposta padrão, repetida sem 2º turno, teto do buffer"),
    ("CARREGAR · n8n", AZUL, "carregar",
     "Papel: buscar a configuração e os dados da Desk e montar o pedido do turno\nEntra: Mensagem + chatBotId\nSai: corpo do POST /atender + token",
     [("Puxar chatbot\n(campo de prompt, empresa)", CODIGO), ("Pegar token da empresa", CODIGO), ("IDs de ### CAMPOS e de ### FILA DE FALHA", CODIGO),
      ("Banco do helpdesk: campos personalizados e opções", CODIGO), ("Montar pedido do turno", CODIGO)],
     "OBRIGATÓRIOS (seção 3.1)\nNenhum próprio. Leva ao /atender as decisões do cliente (seção 4.3): conexão, regulado, expiração, modelos"),
    ("MÁQUINA  (POST /atender) · serviço", VERDE, "maquina",
     "Papel: decidir o turno e redigir a resposta\nEntra: pedido do turno + token de serviço\nSai: duplicada, texto, acoes, ou erro com id",
     [("1 Entrada do serviço: token, configuração, trava, mensagem repetida, estado", CODIGO),
      ("1b VERIFICADOR DO CONTEXTO: identidade, configuração, estado, lista fechada do turno (F3)", VERIFICA),
      ("2 Caminho por regra, sem LLM: forma conferida da expectativa, opção, CPF, data", CODIGO),
      ("3 Extrator SÓ TRADUZ: trechos literais com ato e menções, sem ver o estado", LLM),
      ("3b VERIFICADOR DO EXTRATOR (F4): trecho escrito na mensagem, cobertura, atos", VERIFICA),
      ("4 Ligar em código (A1 a A5), pelo termo do assunto; sobra → apontador na lista fechada (F4b)", CODIGO),
      ("5 Investigar por assunto: o que a base tem em dia, o que falta, qual opção muda a resposta", CODIGO),
      ("5b Busca híbrida nas informações: palavra, significado e número → reranker → 8 candidatos", CODIGO),
      ("5c Resolver: guardas T0 a T8 e tabela de transições; pergunta do catálogo gravada como expectativa", CODIGO),
      ("6 Narrador: recebe orientação, nunca frase. Mesma pergunta e mesma informação → fala já aprovada (7.2)", LLM),
      ("6b VERIFICADOR DO NARRADOR: bastidor, aviso, variável, 1 pergunta, fatos só da entrada; senão, reserva", VERIFICA),
      ("7 Ações: transferência (setor ou pessoa), nota com todas as solicitações, campos", CODIGO),
      ("8 Gravar: estado, registro do turno (replay) e Langfuse Cloud", CODIGO)],
     "OBRIGATÓRIOS (seção 3.1)\nO1 diz que é assistente virtual · O2 pessoa a qualquer momento · O3 só informações do negócio · O4 regra da conexão (24 h só oficial) · "
     "O5 modelo reserva · O6 tempo · O7 versão · O8 manipulação · O9 consumo · O10 retenção · O11 expira pela regra do cliente · O12 turno como par · O15 métricas · "
     "O16 estado só por ligação conferida ou guarda · O17 toda LLM com verificador · O18 Langfuse Cloud"),
    ("SAÍDA E AÇÕES · n8n", AZUL, "saida",
     "Papel: entregar a resposta e executar na Desk o que a máquina decidiu\nEntra: resposta do /atender + token\nSai: mensagens, transferência, nota, campos",
     [("Duplicada? → só libera a trava", CODIGO), ("GUARDA: mensagem nova no turno ou humano assumiu? → não envia", CODIGO), ("Montar resposta (até 2 bolhas)", CODIGO), ("Enviar bolha + espera 3 s", CODIGO),
      ("Liberar trava", CODIGO), ("Transferir para o setor, ou para o setor e a pessoa\n(corpo pronto da máquina)", CODIGO), ("Nota interna", CODIGO),
      ("Campos personalizados 1 a 5\n(formato e corpo prontos da máquina)", CODIGO), ("Nunca finaliza o ticket", CODIGO)],
     "OBRIGATÓRIOS (seção 3.1)\nO6 espera até 60 s; passou → Falha\nO4 nota da regra da conexão, sem reescrever\nGuarda de envio (seção 5.1)"),
]

NOTAS = [
    ("ASSUNTOS DA MENSAGEM (seções 8 a 8.8)\n· cada pedido ou pergunta vira assunto; um fica ativo, os outros esperam na ordem do cliente e são anunciados\n"
     "· termo do assunto (### ASSUNTOS | termos:) = âncora; o que sobra é marca não conferida: diz o que entendeu ou pergunta, nunca fecha, transfere nem coleta\n"
     '· toda pergunta vem do catálogo e é gravada como expectativa: "ok" no "algo mais?" fecha; "ok" no "posso transferir você?" transfere\n· fora do negócio: recusa curta\nCasos CB-001 a CB-041.'),
    ("RESPONDER COM O QUE TEM (seção 8.4)\n· tem uma parte: diz o que tem, nomeia o que falta e pergunta se pode transferir\n· opção só quando muda a resposta, com o que a base tem\n"
     "· pergunta repetida: explica de outro jeito; na terceira vez, transfere\n· nada na base: sozinha e sem assunto em andamento, avisa e transfere; senão, pergunta se pode transferir\n"
     "· a base tem dono, responsável, data e validade; vencido não é dito (10.2)"),
    ('ABERTURA E MOTIVO ANTES DE TRANSFERIR (seção 9)\n· toda interação tem abertura; o tipo é do framework: padrão (boas-vindas) ou reclamação (identifica-se e lamenta, sem "seja bem-vindo")\n'
     "· pedido de pessoa ou reclamação sem motivo: acolhe e pergunta o motivo, uma vez; com motivo, setor do assunto; insistiu ou sem setor, setor geral\n"
     "· dado sozinho não é motivo\n· ### USUARIOS: pessoa pedida pelo nome → motivo → setor dela"),
    ("VERIFICADORES (seção 3.2)\nTodo LLM tem verificador em código, sem exceção. O extrator só traduz; a máquina não confia em LLM: recebe só saída verificada e confere de novo."),
]


def desenhar() -> Quadro:
    q = Quadro("fluxo-chatbot")
    q.texto(X, 20, "Fluxo do chatbot (porte P): do webhook às ações", 34)
    q.texto(X, 70, "v2.0 · 31/12/2026 · Framework 2.14 · modelos de texto: Claude Haiku 5.5 e Gemini 3.5 Flash-Lite", 16, "#495057")
    y0 = q.caixa(XS[2], 20, 2 * W + VAO, "Azul: bloco no n8n · Verde: bloco no serviço · Roxo: nó com LLM · Laranja forte: verificador em código (sem LLM)\n"
                 "Amarelo: post-it do bloco · Laranja claro: README do bloco · Rosa: obrigatórios · Vermelho: ramo de falha · Ciano: regra do turno inteiro", traco="#adb5bd") + 24

    alto = max(q.altura(b[3], W, 14) for b in BLOCOS)
    baixos, topo = [], y0 + alto + 20
    for x, (nome, (traco, fundo), readme, papel, nos, obrigatorios) in zip(XS, BLOCOS, strict=True):
        q.caixa(x, y0, W, papel, alto, traco="#f08c00", fundo="#fff3bf")
        y = q.caixa(x, topo, W, nome, 44, 16, "#343a40", "#343a40", "#ffffff", "center") + 8
        alturas = [max(56, q.altura(t, NO, 14)) for t, _ in nos]
        fim = q.caixa(x, y, W, h=sum(alturas) + 20 * (len(nos) - 1) + 48, traco=traco, fundo=fundo, espessura=2, fundo_de_bloco=True)
        yn = y + 24
        for i, ((texto, tipo), h) in enumerate(zip(nos, alturas, strict=True)):
            if i:
                q.seta([(x + W / 2, yn - 19), (x + W / 2, yn - 1)], espessura=1.5)
            yn = q.caixa(x + (W - NO) / 2, yn, NO, texto, h, fundo=FUNDO[tipo], alinhar="center", espessura=2 if tipo == VERIFICA else 1) + 20
        fim = q.caixa(x, fim + 20, W, f"README: docs/blocks/{readme}.md\nler antes de construir ou mudar o bloco", traco="#e8590c", fundo="#ffe8cc") + 10
        baixos.append(q.caixa(x, fim, W, obrigatorios, traco="#a61e4d", fundo="#fcc2d7"))
    for a, b in pairwise(XS):
        q.seta([(a + W + 2, topo + 90), (b - 2, topo + 90)])

    # Falha: embaixo da Entrada e do Carregar; o erro sai da Máquina
    yf, largo = max(baixos[0], baixos[1]) + 50, 2 * W + VAO
    q.caixa(X, yf, largo, "FALHA · n8n", 44, 16, "#c92a2a", "#c92a2a", "#ffffff", "center")
    y = q.caixa(X, yf + 52, largo, "Falha da máquina → mensagem de falha (genérica) → transferir para a fila de falha (### FILA DE FALHA), se houver → nota com o motivo → liberar trava\n"
                "O13: o cliente nunca fica sem resposta. A fila de falha é só para falha (inclui teto de consumo, 429).", traco="#c92a2a", fundo="#ffe3e3") + 10
    papel = "Papel: cliente nunca sem resposta\nEntra: erro da máquina\nSai: mensagem, transferência, nota"
    h = q.altura(papel, W, 14)
    q.caixa(X, y, W, papel, h, traco="#f08c00", fundo="#fff3bf")
    fim_falha = q.caixa(XS[1], y, W, "README: docs/blocks/falha.md\nler antes de construir ou mudar o bloco", h, traco="#e8590c", fundo="#ffe8cc")
    meio = XS[2] - VAO / 2
    q.seta([(XS[2] - 2, yf - 60), (meio, yf - 60), (meio, yf + 22), (X + largo + 2, yf + 22)], "#c92a2a", tracejado=True)
    q.texto(XS[1] + 90, yf - 34, "erro 401 · 422 · 429 · 5xx · > 60 s", 14, "#c92a2a")

    # Regras que valem para o turno inteiro, embaixo de tudo, em duas colunas
    y = max(*baixos, fim_falha) + 40
    for esquerda, direita in (NOTAS[:2], NOTAS[2:]):
        h = max(q.altura(esquerda, largo, 14), q.altura(direita, largo, 14))
        q.caixa(X, y, largo, esquerda, h, traco="#0c8599", fundo="#c5f6fa")
        y = q.caixa(XS[2], y, largo, direita, h, traco="#0c8599", fundo="#c5f6fa") + 16
    return q


if __name__ == "__main__":
    desenhar().gravar()
