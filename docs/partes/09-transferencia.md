> Parte do [Framework Chatbot](https://github.com/mathpr9-code/framework-chatbot). Gerada do `FRAMEWORK.md`, o documento único: edite lá, não aqui.

## 9. Regras de transferência (ordem fixa; vale a primeira)

A tabela completa, com as 15 regras do Resolver e o que cada nó faz, está em `docs/maquina.md`. Resumo:

**Toda transferência tem assunto**, que é o que o cliente pediu. O destino é o cruzamento do assunto com o setor: o setor do assunto configurado; senão, o **setor geral**. O extrator nunca escolhe setor. Cliente que só mandou dados, sem dizer do que se trata: a IA pergunta o assunto. A fila de falha (`### FILA DE FALHA`) é só para falha da máquina, e quem a usa é o n8n.

1. Cliente pediu uma pessoa (inclusive pelo nome, `### USUARIOS`: o destino é o setor da pessoa, com o usuário) ou reclamou do atendimento (ato com trecho literal, seção 3.2), **com o motivo conhecido** (assunto ou pedido) → `transfer`, com a abertura do tipo certo: padrão para o pedido de pessoa; de reclamação (identifica-se, lamenta, sem "seja bem-vindo") para a reclamação.
2. O mesmo, **sem o motivo** (dado sozinho não é motivo) → nada transfere na hora: a IA acolhe e pergunta o motivo uma vez ("antes de encaminhar, poderia me dizer do que se trata?"), porque muitas vezes é uma dúvida que ela resolve. Com o motivo → setor do assunto; continuou sem motivo ou insistiu → `transfer` para o setor geral, com o que ele escreveu na nota. Toda configuração tem um setor geral de atendimento. Um assunto marcado `| abertura: reclamacao` pelo implantador usa a abertura de reclamação e transfere direto depois dos dados.
3. Solicitação sem entrada na tabela de respostas (seção 10), respondida só em parte, ou repetida pela terceira vez (decisões de 03/12 e 30/12/2026, solicitação por solicitação). **Uma solicitação só, sem nada a responder e sem assunto em andamento** → `transfer` (motivo `duvida_sem_resposta`): a IA avisa que não tem essa informação, nomeando o assunto, e passa para quem pode ajudar. **Uma só, respondida em parte; uma sem resposta com assunto em andamento (CB-009); ou mais de uma e alguma sem resposta** → a IA responde o que sabe, avisa o resto e pergunta "posso transferir você?" (`aguardando_confirmacao`); sim → `transfer` para o setor do assunto em andamento ou o geral, com todas as solicitações na nota; não → "posso ajudar em algo mais?". **Terceira vez da mesma pergunta** → `transfer`. Quem escolhe a entrada de cada pergunta é o Investigar, em código; a máquina confere, decide e transfere, e o estado guarda o desfecho de cada solicitação.
4. Mesmo dado inválido 3 vezes → `transfer` (motivo `campo_invalido`).
5. `sem_progresso` ≥ 3 → `transfer`. Responder uma dúvida conta como avanço.
6. Assunto identificado e todos os dados dele coletados (ou, sem assuntos configurados, todos os campos) → a IA pergunta se pode ajudar em algo mais antes de passar (`oferecendo_ajuda`); "não" → `transfer` para o setor do assunto (fim do pré-atendimento). Assunto marcado `| abertura: reclamacao` transfere direto, sem a pergunta.
7. Pedido que não bate com nenhum assunto configurado → `transfer` para o setor geral, com o pedido na nota.

A posição de cada passo vem da tabela de transições (seção 8.1), e cada transferência passa pela guarda T6 (seção 8.6): **aceite conferido** do "posso transferir você?", pedido explícito de pessoa, assunto de reclamação com os dados coletados, ou nada a responder (regra 3). Assunto ligado só por marca não conferida não transfere: a IA confirma o assunto antes.

Quando o cliente faz uma dúvida no mesmo turno em que a coleta terminaria, o chatbot responde primeiro e só transfere no turno seguinte. Se o cliente só tinha dúvidas, foi respondido e se despediu, é `close`: despedida e nota interna, sem transferir. A IA nunca finaliza o ticket.

Horário (padrão para todo cliente): vem do setor. A máquina olha o horário do setor de destino na hora de transferir. Fora do horário, a mensagem de transferência é trocada pela de fora do horário, com `{retomada}` calculado pela máquina ("amanhã, a partir das 8h"). A mensagem só sai depois de o assunto estar identificado e os dados pedidos: o cliente sabe que foi entendido e quando terá retorno.

