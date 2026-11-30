# Blocos do fluxo do chatbot

Um README por bloco do fluxo desenhado em `diagramas/fluxo-chatbot.excalidraw.json`. No quadro, cada bloco tem um post-it com papel, entra e sai, e outro apontando para o arquivo daqui. O agente de código lê o README do bloco antes de mexer nele; bloco novo ou mudado só depois de desenho e aprovação (framework, seção 12.5).

| Bloco | Onde | README |
|---|---|---|
| Entrada (padrão IA e chatbot) | n8n | `entrada.md` |
| Carregar | n8n | `carregar.md` |
| Máquina | serviço `/atender` | `maquina.md` |
| Saída e ações | n8n | `saida.md` |
| Falha | n8n | `falha.md` |

Cada README tem a linha **Obrigatórios**: os itens da seção 3.1 do framework que o bloco cumpre. Mudar o bloco não pode quebrar nenhum deles.

No repositório do serviço, estes READMEs ficam em `docs/blocks/` e os quadros em `docs/architecture/diagrams/`; por isso os post-its e o `FRAMEWORK.md` citam esses caminhos.
