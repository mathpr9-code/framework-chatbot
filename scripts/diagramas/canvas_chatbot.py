"""Gera diagramas/canvas-chatbot (.excalidraw.json e .png): o quadro da Etapa 0, copiado para cada cliente.

    python scripts/diagramas/canvas_chatbot.py
"""
from __future__ import annotations

from quadro import Quadro

X, W, VAO = 40, 310, 24
COLUNAS_X = [X + i * (W + VAO) for i in range(6)]
TOTAL = 6 * W + 5 * VAO
ESCURO, AMARELO, VERDE, ROXO, CINZA, ROSA = "#343a40", "#fff3bf", "#d3f9d8", "#e5dbff", "#e9ecef", "#fcc2d7"

COLUNAS = [
    ("1 ENTRADA", ROXO, "n8n · só código\n(LLM só converte mídia)",
     "Entrada padrão (IA e chatbot)\n· M2 áudio → transcrição\n· M3 imagem → visão, JSON estrito\n· B3 buffer deslizante\n· trava por ticket\n· sai: nó Mensagem",
     "· mídia: M1 | M2 | M3\n· modelos de áudio e imagem\n· buffer <20 s> · trava <120 s>\n· estado expira: <24 h | prazo | não>"),
    ("2 INTERPRETAR", ROXO, "LLM: extrator (+ apontador)\nHaiku 5.5 ou Gemini 3.5 Flash-Lite",
     "Controle do turno (5.1, 8.3)\n· regra antes: forma conferida da expectativa, opção, CPF, data\n· traduzir: trechos literais com ato, sem estado e sem histórico\n"
     "· ligar em código (A1 a A5), pelo termo do assunto; sobra → apontador na lista fechada: marca não conferida\n· verificador (F4, F4b): trecho, cobertura, alvo na lista",
     "· modelo do extrator + reserva\n· ### ASSUNTOS (assunto → setor → termos → dados)\n· ### CAMPOS (IDs de campo e de opção da Desk)\n· ### USUARIOS (pessoas e setores)"),
    ("3 INVESTIGAR", CINZA, "código + busca\n(embedding, reranker)",
     "Árvore por assunto (8.4)\n· busca híbrida (10.1) → 8 candidatos; o Investigar escolhe\n· responde com o que tem e diz o que falta\n· pergunta a opção só quando ela muda a resposta\n"
     "· pergunta repetida: explica de outro jeito; na terceira, transfere\n· vencido não é dito\n· sem dado: lacuna de cobertura → equipe\n· setor, dados que faltam, horário",
     "· ### SOBRE A EMPRESA: cada bloco com dono, responsável, data e, se vence, validade (10.2)\n· ### SETORES e horários (da Desk), com um setor geral"),
    ("4 RESOLVER", CINZA, "só código",
     "RES3 regra em código, LLM só redige\n· guardas T0 a T8 (8.6); sinais em três faixas\n· um assunto ativo; marca não conferida não fecha, não transfere e não coleta\n"
     "· sem resposta: sozinha, avisa e transfere; com outra ou com assunto em andamento, pergunta se pode transferir\n· movimentos: welcome, answer, ask, clarify, transfer, close",
     "· termos por assunto (4.1.1)\n· ordem dos dados e confirmação por assunto\n· abertura: reclamacao, nos assuntos que pedem"),
    ("5 ESCLARECER", ROXO, "LLM: narrador\nHaiku 5.5 ou Gemini 3.5 Flash-Lite",
     "ESC1 pede o dado que falta\nESC5 reformula quando não encaixou\n· recebe orientação (7.1), nunca frase; só a entrada escolhida\n· verificador: bastidor, variável, número fora da entrada → resposta da máquina\n"
     "· até 2 bolhas, uma pergunta\n· piso de hospitalidade (11.3): portões G1 a G5 e R-F em código\n· fala aprovada reaproveitada só com chave exata (7.2)",
     "· modelo do narrador + reserva\n· ### IA (nome)\n· ### PROMPT (tom, sem regra)\n· ### BOAS-VINDAS (convite)\n· ### ENCERRAMENTO (porta aberta)"),
    ("6 TRANSFERIR E FECHAR", CINZA, "código + n8n",
     "TR1 regra fixa\nTR2 sinal na fala, trava em código\nTR4 por setor, ou pessoa pedida pelo nome\n· motivo antes de transferir\n· ordem: mensagem, transferência, nota, campos\n· fora do horário: retomada\n"
     "· mensagem nova ou humano assumiu → não envia\n· nunca finaliza o ticket",
     "· conexão: oficial (janela 24 h) | espelhamento (sem janela)\n· ### TRANSFERENCIA\n· ### FORA DO HORARIO\n· ### FILA DE FALHA (só falha)"),
]

FAIXAS = [
    ("CONTROLE", CINZA,
     "Estado por assunto · registro do turno só de acréscimo · trava no Postgres · mensagem repetida → duplicada · Langfuse Cloud (O18): sessão, trace, scores · suíte de erros\n"
     "Antes de produção: replay em lote das conversas registradas (4.4.1) · auditoria aprovada do commit (15.3)\n"
     "Agente de código: AGENTS.md + CLAUDE.md, até 200 linhas · plano ativo · travas T1 a T5 · regra 16: proposta, causa, sem remendo · regra 17: o que é do responsável, ele roda · só com autorizo"),
    ("BASE DO CLIENTE\n(seção 10.2)", CINZA,
     "Um lugar só para escrever: o campo de prompt. A máquina grava em tabelas e lê só o que está em dia · cada fato em um lugar, com dono, responsável, data e validade\n"
     "Teste de alcance: toda pergunta-ouro chega a uma resposta em dia, e nada repetido, vencido ou sem dono passa no gate · banco muda só por migração numerada"),
    ("MODELOS POR PAPEL\n(nada chumbado, seção 4.2)", AMARELO,
     "O arquiteto escolhe o modelo de cada papel (extrator, narrador, imagem) entre os dois do framework, pelo desafio e pelo budget do cliente; o outro é a reserva testada\n"
     "Texto: Claude Haiku 5.5 · Gemini 3.5 Flash-Lite · áudio: gpt-4o-transcribe · esforço fixo, sem temperatura · prova: rodar_casos.py com os casos do cliente (100% JSON e movimento, custo no budget)"),
    ("ONDE RODA", CINZA,
     "n8n: Entrada, Carregar, Saída e ações, Falha · serviço da máquina (VPS própria, HTTPS): Máquina · Postgres (schema próprio): estado, registro e base · Redis: buffer e trava do n8n\n"
     "Desenvolvimento em Linux; no Windows, dentro do WSL 2, com um .venv por projeto (15.8)"),
    ("SEGURANÇA", CINZA,
     "Manipulação e vazamento de prompt (O8) · teto de consumo (O9) · retenção e exclusão (O10) · segredos no dotenvx (.env cifrado) · token de serviço no /atender (401)\n"
     "Dado pessoal mascarado em registro, log e narrador · injeção de prompt sem efeito: o LLM não executa nada · duplicata e concorrência cobertas · nenhum dado real em clientes/"),
    ("OBRIGATÓRIOS\n(todo chatbot, seção 3.1)", ROSA,
     "O1 diz que é assistente virtual · O2 pessoa a qualquer momento (regulado: na hora) · O3 só informações do negócio · O4 regra da conexão (24 h só na oficial) · O5 modelo reserva\n"
     "O6 orçamento de tempo · O7 modelos por versão · O8 manipulação · O9 consumo · O10 retenção · O11 estado expira pela regra do cliente · O12 turno como par\n"
     "O13 nunca sem resposta · O14 toda mensagem tem resposta · O15 métricas por turno · O16 estado por assunto só por ligação conferida ou guarda · O17 toda LLM com verificador · O18 Langfuse Cloud\n"
     "Nenhum se desliga."),
]


def desenhar() -> Quadro:
    q = Quadro("canvas-chatbot")
    q.texto(X, 20, "Quadro da arquitetura — Chatbot (porte P)", 34)
    q.texto(X, 70, "Modelo v2.0 · 31/12/2026 · Framework 2.14 · Etapa 0: decidir nas caixas amarelas (4.3) · copiar para clientes/<slug>/", 16, "#495057")

    cliente = ("FAIXA DO CLIENTE  (preencher)\nCliente: <nome>    ·    O que faz: <uma frase>\n"
               "Tamanho da operação: <pessoas no WhatsApp> · <setores> · <conversas por dia> · horário: <...>\n"
               "O que espera do chatbot: <problema que resolve>\n"
               "Conexão: <API oficial | espelhamento> · template 24 h: <sim | não> · setor regulado: <sim | não> · guarda dos dados: <dias> · budget: <R$ por mês>\n"
               "Indicadores (3): <ex.: % que chega ao setor com dados completos · tempo até o 1º humano · dúvidas resolvidas sem humano>\n"
               "Responsabilidades chatbot × equipe: clientes/<slug>/responsabilidades.md   ·   Pendências: <com responsável>")
    escolha = ('TESTE DE ESCOLHA CHATBOT × IA  (seção 2.1): qualquer "sim" → IA\n1 consulta/grava em sistema?  ☐   2 resposta depende do cliente?  ☐\n'
               "3 processo com etapas e confirmação?  ☐   4 decide com regra de negócio?  ☐\n5 informações não cabem no formato?  ☐   6 precisa mandar primeiro?  ☐\n"
               "7 interpreta dado sensível?  ☐   8 espera que resolva sozinho?  ☐\nResultado: <chatbot | IA>     Classe de risco: BAIXA\n(dado pessoal comum: máscara fixa da máquina)")
    w1, w2 = 4 * W + 3 * VAO, 2 * W + VAO
    h = max(q.altura(cliente, w1, 16), q.altura(escolha, w2, 15))
    q.caixa(X, 110, w1, cliente, h, 16, fundo=AMARELO)
    y = q.caixa(COLUNAS_X[4], 110, w2, escolha, h, 15, fundo=AMARELO) + 24
    y = q.caixa(X, y, TOTAL, "DECISÃO EM CÓDIGO (3.2, 3.3, 8 a 8.6): regra antes do LLM → trechos com ato → ligar (A1 a A5; o resto, marca não conferida) → árvore por assunto "
                "→ guardas T0 a T8 → pergunta do catálogo · o LLM só traduz e redige", tamanho=18, fundo="#d0ebff", alinhar="center") + 24

    topo = y
    altos = [max(q.altura(c[i], W, t) for c in COLUNAS) for i, t in ((0, 17), (2, 15), (3, 14), (4, 15))]
    for i, (nome, cor, quem, fixa, por_cliente) in enumerate(COLUNAS):
        x, y = COLUNAS_X[i], topo
        y = q.caixa(x, y, W, nome, altos[0], 17, fundo=ESCURO, traco=ESCURO, cor="#ffffff", alinhar="center") + 8
        y = q.caixa(x, y, W, quem, altos[1], 15, fundo=cor, alinhar="center") + 10
        q.texto(x, y, "PEÇA FIXA (igual para todos)", 13, "#2b8a3e")
        y = q.caixa(x, y + 20, W, fixa, altos[2], 14, fundo=VERDE) + 10
        meio = y - 10 - altos[2] / 2
        q.texto(x, y, "POR CLIENTE (preencher)", 13, "#d9730d")
        y = q.caixa(x, y + 20, W, por_cliente, altos[3], 15, fundo=AMARELO)
        if i:
            q.seta([(x - VAO + 1, meio), (x - 1, meio)])
    y += 30

    lado = 270
    for nome, cor, texto in FAIXAS:
        h = max(q.altura(texto, TOTAL - lado - 10, 14), q.altura(nome, lado, 15))
        escuro = "#a61e4d" if cor == ROSA else ESCURO
        q.caixa(X, y, lado, nome, h, 15, fundo=escuro, traco=escuro, cor="#ffffff")
        y = q.caixa(X + lado + 10, y, TOTAL - lado - 10, texto, h, 14, fundo=cor) + 12
    y += 14

    fora = ("NÃO ENTRA NO CHATBOT: se o cliente precisar, é IA (framework de IA)\n· busca fora das informações do negócio (documentos, sistemas) · consulta ou gravação em sistema do cliente · ações e ferramentas\n"
            "· mensagem proativa · decisão com regra de negócio do cliente\n· processo com etapas e confirmação (agendar, alterar, cancelar, negociar)")
    legenda = ("LEGENDA\nVerde: peça fixa do chatbot, igual para todos os clientes (muda só no framework)\nAmarelo: o que o cliente preenche (configuração e parâmetros)\n"
               "Roxo: etapa com LLM · Cinza: só código · Vermelho tracejado: fora do chatbot · Rosa: obrigatórios\nFluxo nó a nó: fluxo-chatbot.excalidraw.json · README de cada bloco: docs/blocks/")
    meia = (TOTAL - VAO) / 2
    h = max(q.altura(fora, meia, 15), q.altura(legenda, meia, 15))
    q.caixa(X, y, meia, fora, h, 15, traco="#c92a2a", fundo="#ffe3e3", tracejado=True)
    y = q.caixa(X + meia + VAO, y, meia, legenda, h, 15, traco="#adb5bd") + 20
    q.caixa(X, y, TOTAL, "CÓDIGOS DAS PEÇAS  (catálogo de peças do framework de IA; Framework Chatbot, seção 12.5)\n"
            "PEÇA FIXA: a opção do catálogo que o chatbot usa sempre, igual para todos. POR CLIENTE: decisão tirada das informações do cliente na Etapa 0 (seção 4.3).\n"
            "M2 Mídia: áudio transcrito e seguido como texto · M3 Mídia: imagem lida por modelo de visão · B3 Buffer: janela deslizante (o tempo recomeça a cada mensagem, com teto)\n"
            "N2 Extrator nível 2: devolve trechos literais com ato e menções, sem ver o estado; a ligação ao assunto é do código (N1 só classifica; N3 interpreta referências)\n"
            "RES3 Resolver: regra ou tabela em código, o LLM só redige · ESC1 Esclarecer: pergunta pelo dado que falta · ESC5 Esclarecer: reformula quando a resposta não encaixou\n"
            "TR1 Transferência por regra fixa · TR2 Transferência por sinal na fala (pediu pessoa, reclamou), com trava em código · TR4 Roteamento por setor", tamanho=15, traco="#adb5bd")
    return q


if __name__ == "__main__":
    desenhar().gravar()
