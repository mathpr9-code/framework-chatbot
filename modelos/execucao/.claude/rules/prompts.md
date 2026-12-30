---
paths:
  - "app/prompts/**"
---

# Prompts do extrator e do narrador

- Antes de escrever ou mudar prompt, chamada, schema ou parâmetro, leia o material do modelo do papel na página de
  Skills do Notion (https://app.notion.com/p/3ec175aaff5280bcb3bcfe6a1bc2a82a): Claude Haiku 5.5 (skill, extrator,
  redator, guia de engenharia da API da Anthropic, guia de RAG) ou Gemini 3.5 Flash-Lite (skill, extrator, redator,
  guia de engenharia da API do Google, guia de RAG). Em dúvida entre os dois, o comparativo de provedores. O que o
  material diz vence a memória do agente.
- Nada de temperatura nem prefill em nenhum papel; o esforço de pensamento é fixo e explícito em cada chamada.
- Prompt muda só com medição antes e depois (`rodar_casos.py`), critério escrito antes e o custo estimado em US$
  dito ao responsável. A escolha vira ADR em `docs/architecture/decisions/`.
- O extrator só traduz: um schema só, trechos literais da mensagem atual com ato; nada de assunto, posição, resposta,
  transferência, setor, confiança ou julgamento.
- O narrador recebe orientação, nunca frase pronta. Exemplos são de empresas fictícias e de segmentos diferentes:
  ensinam o caminho, não a frase.
- Toda fala segue o piso de hospitalidade (seção 11.3): leia a skill `.claude/skills/hospitalidade-conversacional/`
  antes de escrever ou revisar o prompt, os exemplos do narrador, boas-vindas ou encerramento.
- Erro de leitura se corrige no verificador ou na máquina, não acrescentando regra ao prompt.
