# Bloco: Saída e ações

Papel: entregar ao cliente a resposta da máquina e executar, na Desk, o que ela decidiu.
Entra: resposta do `/atender` (`duplicada`, `texto`, `acoes`) + token da empresa.
Sai: mensagens enviadas, transferência, nota interna e campos personalizados na Desk; trava liberada.
Nós (n8n, rascunho, Zona 5): Duplicada?1 (sim → Liberar Lock3) → Montar resposta (o `texto` por `|||`, no máximo 2 bolhas) → Loop Over Items: Enviar resposta da IA + Wait → Liberar Lock → If (`acoes.transferencia`) → Transferencia (PUT `ticket/update/{acoes.transferencia.ticket_id}` com o corpo `acoes.transferencia.payload`: `{queueId}` para o setor, `{queueId, userId}` para o setor com a pessoa pedida; a máquina monta, o n8n repassa) → Montar Nota Interna → Enviar Nota Interna → Campos DeskRio (um item por campo, com o corpo escrito no `formato` que veio: JSON ou multipart) → Qual campo? (pelo `no`) → Campo Personalizado 1 a 5 (iguais: `PUT extrainfo/{contact_id}` com corpo raw e o Content-Type do formato, para qualquer tipo de campo caber em qualquer nó). Sem transferência: Nota sem transferir? (`acoes.nota_interna`) → nota → campos, ou direto aos campos.
Usa LLM: não.
Parâmetros por cliente: nenhum; o token vem da empresa (Companies.externalToken), em todos os envios.
Depende de: blocos Carregar e Máquina; API da Desk.
Regras: **ordem: mensagem → transferência → nota → campos** (decisão do responsável, 02/12/2026); **a máquina escolhe o nó de cada campo e monta o payload** (`no`, `formato`, `contact_id`, `payload`; decisão do responsável, 03/12/2026): **um nó por campo, na ordem de `### CAMPOS`** (5 no máximo, de qualquer tipo); cada nó lê o `formato` e o `payload`: JSON para texto (o valor é o texto, sem ID) e múltipla (os IDs das opções), multipart para opção única (o ID da opção), como nos fluxos da Manu e da Nexfar; campo de contato sem `ticketId`; o n8n só entrega; executa exatamente o que veio; nunca finaliza o ticket; nunca reescreve o texto.
Pendente: a guarda de envio por mensagem nova durante o turno (framework 5.1, TUR-008). "Humano assumiu" não precisa de mecanismo: depois da transferência a Desk não chama mais o chatbot (decisão do responsável, 02/12/2026).
Erros previstos: campo com erro → a execução registra.
Testes: execução na conta de teste gravando texto, opção única e múltipla, deixando a nota e transferindo para o setor certo (critério da etapa 5).
Obrigatórios (framework, seção 3.1): O6 espera até 60 s pelo `/atender` (passou → Falha); executa a nota da regra da conexão (O4) sem reescrever.
Status: rascunho atualizado em 03/12/2026 (plano de go-live, passo 6): nós lendo `acoes.transferencia` e o `no`, `formato` e `payload` de cada campo; falta a execução real que o responsável vê (passo 9).
