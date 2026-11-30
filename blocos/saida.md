# Bloco: Saída e ações

Papel: entregar ao cliente a resposta da máquina e executar, na Desk, o que ela decidiu.
Entra: resposta do `/atender` (`duplicada`, `texto`, `acoes`) + token da empresa.
Sai: mensagens enviadas, campos personalizados gravados, nota interna e transferência na Desk; trava liberada.
Nós ou módulos (n8n): Duplicada? (sim → só libera a trava) → Montar resposta (divide em até 2 bolhas) → Loop: Enviar + Wait 3 s → Liberar Lock → Campos DeskRio → Qual campo? (posição 1 a 5) → Campo Personalizado 1…5 → If `transferir_para` → Montar e Enviar Nota Interna → Transferência (PUT `ticket/update`).
Usa LLM: não.
Parâmetros por cliente: nenhum; o token vem da empresa.
Depende de: blocos Carregar e Máquina; API da Desk.
Regras: guarda de envio (framework 5.1): logo antes de enviar, confere se chegou mensagem nova do cliente durante o turno ou se um humano assumiu o ticket; se sim, não envia nada. Executa exatamente o que veio, na ordem fixa; campos antes da nota e da transferência; nunca finaliza o ticket; nunca reescreve o texto.
Erros previstos: falha ao gravar campo → segue com nota e transferência e registra; falha na transferência → nota com o motivo (a definir).
Testes: TUR-007 e TUR-008 (guarda de envio); execução na conta de teste gravando texto, opção única e transferindo para o setor certo (critério da etapa 5).
Obrigatórios (framework, seção 3.1): O6 espera até 60 s pelo `/atender` (passou → Falha); executa a nota da regra da conexão (O4) sem reescrever.
Status: desenhado; construção na etapa do fluxo n8n.
