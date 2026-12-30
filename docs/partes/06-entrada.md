> Parte do [Framework Chatbot](https://github.com/mathpr9-code/framework-chatbot). Gerada do `FRAMEWORK.md`, o documento único: edite lá, não aqui.

## 6. Entrada padrão (igual para IA e chatbot)

A entrada é o mesmo bloco para todo fluxo em n8n, IA ou chatbot. A implementação de referência é o fluxo "Fluxo padrão" do n8n, descrito nó a nó no framework de IA (seção "Desenho do fluxo — passo 0.7b", lido em 30/11/2026). Toda construção parte do nó **Mensagem**: é o texto único do turno, já com mídia convertida, buffer consolidado e trava assumida. Daí em diante começa o que é do chatbot.

```txt
Webhook (DeskRio, responde na hora)
  → tipo da mensagem: texto | áudio (transcreve) | imagem (descreve) | sem URL → pede para reenviar
  → Filtra webhook (normaliza: mensagem, áudio, imagem, legenda, nome, telefone, ticket)
  → Buffer Redis (janela deslizante) → só a última execução segue
  → Trava por ticket (Redis, com TTL)
  → Consolidar mensagens → Mensagem
```

| O que é igual em todo cliente | O que muda por cliente (parâmetro do bloco, em `clientes/<slug>/parametros.md`) |
|---|---|
| Os nós e a ordem | Prompt de leitura de imagem (categorias e o que descrever) |
| Conversão de áudio e imagem em texto, com fallback | Janela do buffer e TTL da trava (padrão do chatbot: 20 s e 120 s) |
| Trava por ticket e janela deslizante | Credencial da Desk e fuso |
| O LLM da entrada só converte mídia; não decide nada | Mensagens de fallback de mídia |

Depois do nó Mensagem, no chatbot vêm quatro blocos (desenho em `docs/architecture/diagrams/fluxo-chatbot.excalidraw.json`, README de cada um em `docs/blocks/`):

| Bloco | Onde | O que faz |
|---|---|---|
| Carregar | n8n | Lê o campo de prompt do chatbot e o token da empresa (banco do helpdesk), os IDs dos campos personalizados e das opções, e monta o pedido do `/atender` |
| Máquina | serviço | `POST /atender`: entrada do serviço, Interpretar, Validar, Investigar, Resolver, Esclarecer, Gravar |
| Saída e ações | n8n | Bolhas, transferência, nota interna, campos personalizados, libera a trava |
| Falha | n8n | Máquina fora do ar ou erro: mensagem de falha, fila de falha, nota com o motivo |

O que o framework de IA pede para a próxima versão da Entrada padrão também vale aqui: deduplicar pelo id da mensagem do provedor, responder tipo não suportado (figurinha, documento, localização, contato), teto máximo de espera do buffer, marca de origem do texto (digitado, transcrito, lido de imagem) e liberação explícita da trava no fim do turno.

