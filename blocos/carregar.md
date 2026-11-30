# Bloco: Carregar

Papel: buscar a configuração do chatbot e os dados da Desk que a máquina precisa, e montar o pedido do turno.
Entra: nó Mensagem do bloco Entrada + `chatBotId` e `ticketId`.
Sai: corpo do `POST /atender` (`docs/contratos/atender.md`): `company_id`, `chatbot_id`, `ticket_id`, `chave_mensagem`, `mensagem`, `cliente_nome`, `prompt_bruto`, `campos_do_banco`; e o token da empresa para os nós de ação.
Nós ou módulos (n8n): Puxar chatbot (banco do helpdesk: campo de prompt e empresa) → Pegar token da empresa → Code "IDs dos campos" (lê `### CAMPOS` e `### FILA DE FALHA`) → Consulta "Campos do chatbot" (campos personalizados e opções, por ID e empresa) → Code "Montar pedido do turno".
Usa LLM: não.
Parâmetros por cliente: nenhum no fluxo; tudo vem do campo de prompt do chatbot (configuração do cliente).
Depende de: bloco Entrada; banco do helpdesk; campo de prompt preenchido (`clientes/<slug>/campo-prompt.txt`).
Regras: não interpreta a mensagem; não separa as seções do campo de prompt (quem separa é a máquina), exceto `### CAMPOS` e `### FILA DE FALHA`, que o n8n precisa mesmo com a máquina fora; valores entram no SQL como parâmetros.
Erros previstos: chatbot sem campo de prompt → a máquina devolve 422 e o bloco Falha assume; campo com ID inexistente → lista vazia, a máquina segue sem ele.
Testes: mocks de pedido em `docs/contratos/`; fluxo de teste do `/atender`.
Obrigatórios (framework, seção 3.1): nenhum próprio; leva ao `/atender` o que a máquina precisa para O2 e O4 (as decisões do cliente da seção 4.3 que estiverem na configuração: conexão, setor regulado, expiração, modelos).
Status: desenhado; nós novos a construir na etapa 5.
