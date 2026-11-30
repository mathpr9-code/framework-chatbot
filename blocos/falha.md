# Bloco: Falha

Papel: garantir que o cliente nunca fique sem resposta quando a máquina não responde.
Entra: saída de erro do nó da máquina (401, 422, 5xx ou mais de 60 s).
Sai: mensagem de falha ao cliente, transferência para a fila de reserva, nota interna com o motivo, trava liberada.
Nós ou módulos (n8n): Falha da máquina → Fila de reserva (Code: lê `### FILA DE FALHA`) → Tem fila? → Transferir (falha) → Mensagem de falha → Enviar → Nota de falha → Liberar Lock.
Usa LLM: não.
Parâmetros por cliente: `### FILA DE FALHA` no campo de prompt.
Depende de: bloco Carregar (token e fila lidos antes da máquina).
Regras: não depende da máquina para nada; a fila de reserva é só para falha, nunca para transferência normal; mensagem genérica, sem nome de atendente.
Erros previstos: sem `### FILA DE FALHA` → só pede para reenviar; Desk fora do ar → registra no log do n8n.
Testes: erro provocado no fluxo de teste do `/atender` (mesmo `id` na resposta, no log e no Langfuse).
Obrigatórios (framework, seção 3.1): O13 cliente nunca sem resposta (erro, máquina fora do ar, mais de 60 s ou teto de consumo O9 com 429).
Status: desenhado; construção na etapa do fluxo n8n.
