# Regra 17 e releitura inteira do framework

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro (`autorizo D10`)
**Origem:** MP-AI, regra 19 (comandos do Matheus). Aqui a numeração segue a do chatbot, e o texto diz "responsável".

## Decisão

1. **Regra 17.** Comando que mexe no que é do responsável (instalar o que é protegido, enviar ao GitHub, deploy, banco, n8n, segredos) o agente não
   roda por conta própria: entrega o comando pronto, diz onde rodar e o que deve aparecer; o responsável roda e devolve a saída. Testes,
   conferências e auditoria, o agente roda.
2. **Releitura linha a linha** do `FRAMEWORK.md`, dos `blocos/`, dos modelos e das instruções, corrigindo o que ficou velho ou se contradizia.
3. **Versão 2.14**, com o que entrou de D1 a D10.

## Decisão de 03/12/2026 que tinha sumido do texto

O CB-009 estava só em `blocos/maquina.md`. O `FRAMEWORK.md` e o `app/investigar.py` transferiam na hora toda pergunta sozinha sem resposta. Voltou a
valer o que foi decidido: a necessidade contada pelo cliente é respondida com a base antes de transferir; com um assunto em andamento, a pergunta
sem resposta leva ao aviso e ao "posso transferir você?". Sem assunto em andamento, transfere no mesmo turno. A terceira vez da mesma pergunta
transfere nos dois casos (decisão de 30/12).

## Entre duas decisões, valeu a mais nova

- **Campo classificado pela conversa:** em 03/12 a opção vinha do extrator; em 04/12 (três faixas) e 28/12 (um schema só, sem assunto nem
  opção) passou a ser do código, pelo reranker. O texto dizia as duas coisas.
- **Assunto e resposta da base:** até a 2.12 vinham do extrator; desde 28/12 são da ligação e do Investigar. Várias seções ainda diziam o antigo.

## O que não foi decidido aqui

Os pontos em aberto da seção 11.3 (pedido de pessoa sem motivo, "algo mais?" antes de transferir, momento completo e gentileza) continuam do
responsável.
