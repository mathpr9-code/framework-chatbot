# <Cliente> — Parâmetros dos blocos

Passos 0.6 e 0.7 (`FRAMEWORK.md`, seções 4.2 e 6). Só o que muda por cliente; os nós e a ordem são do framework. Os modelos são escolhidos pelo arquiteto, pela arquitetura, pelo desafio e pelo budget do cliente.

| Bloco | Parâmetro | Valor |
|---|---|---|
| Modelos | Extrator e reserva (com versão) | |
| Modelos | Narrador e reserva (com versão) | |
| Modelos | Transcrição de áudio · leitura de imagem | |
| Modelos | Prova: `rodar_casos.py` com os casos do cliente (JSON, movimento, custo e latência por turno) | |
| Entrada | Prompt de leitura de imagem (o que descrever) | |
| Entrada | Janela do buffer / TTL da trava | 20 s / 120 s |
| Entrada | Mensagens de fallback de mídia | |
| Carregar | Chatbot e empresa no helpdesk | |
| Falha | Fila de falha | |
