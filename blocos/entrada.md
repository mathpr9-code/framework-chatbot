# Bloco: Entrada

Papel: transformar o evento da Desk no texto único do turno, com mídia convertida, mensagens consolidadas e a trava do ticket assumida.
Entra: evento do webhook da Desk (`ticketId`, `chatBotId`, `lastMessage`, `lastMediaMessage`, `mediaType`, contato).
Sai: nó **Mensagem** (texto do turno) + `ticketId`, nome e telefone. Daqui em diante começa o bloco Carregar.
Nós ou módulos (n8n): Webhook → mensagem com erro? (espera 3 min e recarrega do banco) → É texto? / Audio Permite / Permite Image? → transcrição de áudio ou leitura de imagem (com fallback) → Filtra webhook → Criando Buffer → Wait → Puxar Buffer → última mensagem? → Check lock / Set Lock → Apaga Buffer → Consolidar Mensagens → Mensagem.
Usa LLM: sim, só para converter mídia em texto: transcrição de áudio e leitura de imagem (JSON estrito), cada uma com o modelo escolhido para o cliente no catálogo (framework, seção 4.2; hoje `gpt-4o-transcribe` no áudio). Não decide nada.
Parâmetros por cliente: prompt de leitura de imagem; janela do buffer (padrão 20 s); TTL da trava (padrão 120 s); mensagens de fallback de mídia; credencial da Desk.
Depende de: Redis; credencial da Desk.
Regras: é o mesmo bloco para IA e chatbot (Entrada padrão, framework seção 6); não chama a máquina; não responde ao cliente, exceto fallback de mídia.
Erros previstos: mídia sem URL → fallback pedindo reenvio; mensagem "Erro ao carregar" → espera e recarrega; duas execuções no mesmo ticket → a trava segura a segunda.
Testes: execução de referência na conta de teste (texto, áudio, imagem, três mensagens seguidas).
Obrigatórios (framework, seção 3.1): O14 toda mensagem tem resposta (tipos não suportados com resposta padrão, mensagem repetida sem segundo turno, teto de espera do buffer).
Status: desenhado. Pendências do padrão: dedup pelo id do provedor, resposta para tipo não suportado, teto do buffer, origem do texto, TTL no buffer.
