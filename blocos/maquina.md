# Bloco: Máquina

Papel: decidir o turno e redigir a resposta. É o chatbot propriamente dito.
Entra: pedido do `POST /atender` (bloco Carregar), com o token de serviço no cabeçalho.
Sai: `duplicada`, `texto` (até 2 bolhas separadas por `|||`) e `acoes` (`campos_personalizados`, `nota_interna`, `transferir_para`); ou erro 401, 409, 422 ou 5xx com `id` rastreável.
Nós ou módulos (serviço da máquina, `docs/maquina.md`): 1 Entrada do serviço (token, configuração, trava, mensagem repetida, estado) → 2 Interpretar (extrator) → 3 Validar → 4 Investigar → 5 Resolver (máquina de estados, 15 regras em ordem fixa) → 6 Esclarecer (narrador) → 7 Ações → 8 Gravar (estado e registro do turno).
Usa LLM: sim, dois papéis: extrator (`app/prompts/extrator.md`, schema estrito gerado da configuração) e narrador (`app/prompts/narrador.md`). O modelo de cada papel vem do catálogo e é escolhido por cliente (framework, seção 4.2); ponto de partida medido: extrator `anthropic/claude-haiku-5.5`, narrador `openai/gpt-6-luna`. Parâmetros por família em `llm._parametros_do_modelo`.
Parâmetros por cliente: nenhum no código; a configuração vem no pedido (campo de prompt).
Depende de: Postgres (schema próprio, papel com permissão mínima); OpenRouter; Langfuse.
Regras: máquina de estados das seções 8, 8.1 e 8.2 (posições, tabela de transições fixa, schema por posição, regras sem LLM) e tabela de respostas do cliente (seção 10); controle do turno da seção 5.1 (pergunta aberta, caminho por regra, eventos com trecho literal, transições permitidas, tabela de respostas, narrador só com a entrada escolhida); o LLM lê e redige, o código decide; nomes para o LLM, IDs para o n8n; nunca finaliza o ticket; dado pessoal mascarado em registro, log e narrador.
Erros previstos: JSON inválido do extrator → 1 reparo, depois `clarify`; narrador falha → resposta montada pela máquina; configuração inválida → 422 com a seção.
Testes: casos TUR-001 a TUR-006 (seção 5.1); `pytest` (suíte inteira, inclusive via HTTP); `scripts/rodar_casos.py` com os modelos reais; replay pelo registro.
Obrigatórios (framework, seção 3.1): O1 aviso de assistente virtual · O2 pessoa a qualquer momento · O3 só informações do negócio · O4 regra da conexão (janela de 24 h só na API oficial) · O5 modelo reserva por papel · O6 orçamento de tempo · O7 modelos fixados por versão · O8 resistente a manipulação · O9 limite de consumo · O10 retenção e exclusão · O11 estado expira pela regra do cliente · O12 turno como par · O15 métricas por turno · O16 posição só por transição aceita e resposta só pela tabela de respostas. Nenhum se desliga por configuração.
Status: pronto (etapas 1 a 4), em produção.
