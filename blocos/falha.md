# Bloco: Falha

Papel: garantir que o cliente nunca fique sem resposta quando a máquina não responde.
Entra: saída de erro do nó "Máquina de Estado" (401, 422, 429, 500 ou mais de 60 s).
Sai: mensagem de falha ao cliente, transferência para a fila de `### FILA DE FALHA`, trava liberada.
Nós (n8n, rascunho, Zona 6): Falha da máquina → Fila de transferência (Code: a fila lida no Carregar) → Mensagem de falha → Enviar mensagem de falha → Tem fila? → Transferir (falha) → Liberar Lock (falha).
Usa LLM: não.
Parâmetros por cliente: `### FILA DE FALHA` no campo de prompt.
Depende de: bloco Carregar (token e fila lidos antes da máquina).
Regras: **a mensagem sempre antes da transferência** (decisão do responsável, 02/12/2026: depois de transferir, a mensagem não chega); não depende da máquina; a fila de falha é só para falha; mensagem genérica, sem nome de atendente (com fila: "já estou passando o seu atendimento para a nossa equipe"; sem fila: pede para reenviar em alguns minutos).
Em aberto (a decidir com o responsável): o 409 (o serviço ainda está respondendo a mensagem anterior do mesmo ticket) hoje também cai aqui; a decisão de 30/11 era só liberar a trava, sem mensagem. A nota interna de falha com o `id` do turno também não está no fluxo.
Erros previstos: envio ou transferência com erro → segue e libera a trava.
Testes: erro provocado no fluxo de teste do `/atender` (mesmo `id` na resposta, no log e no Langfuse).
Obrigatórios (framework, seção 3.1): O13 cliente nunca sem resposta (erro, máquina fora do ar, mais de 60 s ou teto de consumo O9 com 429).
Status: expressões atualizadas no rascunho em 02/12/2026; falta a execução real que o responsável vê.
