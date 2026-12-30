> Parte do [Framework Chatbot](https://github.com/mathpr9-code/framework-chatbot). Gerada do `FRAMEWORK.md`, o documento único: edite lá, não aqui.

## 7. Movimentos conversacionais do chatbot

| Movimento | Quando | O que a IA recebe no payload |
|---|---|---|
| `welcome` | Primeiro turno | O conteúdo mínimo das boas-vindas (nome da assistente, "assistente virtual", empresa); se o cliente já chegou pedindo algo, o passo de entrar no assunto (seção 7.1) |
| `answer` | O cliente fez uma ou mais perguntas, e ao menos uma tem entrada na tabela de respostas (seção 10) | As solicitações, cada uma com o desfecho e, se respondida, **só a entrada escolhida**; se havia um dado a pedir, o campo também (responde e segue na mesma mensagem); se faltou uma parte, ou alguma ficou sem resposta e havia mais de uma, o passo de pedir confirmação da transferência |
| `ask` | Falta um dado do assunto (ou um campo, sem assuntos) | Nome do dado, tipo e, se for opção, a lista de opções permitidas (nomes) |
| `clarify` | O dado veio inválido, ou o extrator falhou duas vezes | O campo pendente e o motivo (ex.: "a opção não está na lista") |
| `transfer` | Regra de transferência bateu | Nome do setor (e da pessoa, se pedida); as solicitações sem resposta; o conteúdo mínimo da transferência; fora do horário, a retomada já calculada (seção 7.1) |
| `close` | O cliente só tinha dúvidas, foi respondido e se despediu | O conteúdo mínimo do encerramento; a ação é só a nota interna (não transfere nem finaliza) |


### 7.1 O payload do narrador é orientação da máquina, não frase (decisão de 02/12/2026)

**O problema.** Quando a máquina entrega uma frase pronta ao narrador, ela engessa o modelo: ele copia a frase, o atendimento fica robótico e o `### PROMPT` do cliente deixa de valer. Usa-se IA generativa justamente para construir a sentença no tom certo. **O certo é passar o conteúdo, não a frase.**

**A regra.** Quem monta o payload é **a máquina** (código, passo 6 da seção 5.1), nunca o extrator nem o narrador. O payload é uma **orientação estruturada**: os passos que a mensagem precisa cumprir e os dados para cumpri-los. O narrador compõe a sentença a partir de cada campo, com as próprias palavras e na voz da persona.

| Campo da orientação | O que carrega | O que o narrador faz com ele |
|---|---|---|
| `passos` | O que a mensagem precisa fazer, na ordem: `boas_vindas`, `responder_duvida`, `explicar_de_novo`, `escolher_opcao`, `fora_do_negocio`, `pedir_dado`, `pedir_de_novo`, `perguntar_assunto`, `acolher_pedido_de_atendente`, `sem_informacao`, `pedir_confirmacao_transferencia`, `transferir`, `oferecer_ajuda`, `encerrar` | Um trecho por passo, na ordem; a pergunta, quando houver, no fim |
| `o_que_aconteceu` | O fato do turno: o cliente informou X, pediu uma pessoa, o dado veio inválido, a dúvida não tem resposta | Reconhece o que o cliente fez antes de pedir o próximo passo |
| `dado` + `motivo` | O dado que falta e por que o chatbot precisa dele (ligado ao assunto) | Pede o dado **dizendo o porquê**, com "por favor"; nunca pede sem motivo |
| `motivo` (em `pedir_de_novo`) | Por que o dado anterior não serviu ("faltou um dígito", "a opção não está na lista") | Explica sem culpar e pede de novo |
| `opcoes` | Lista numerada com os nomes exatos | Apresenta as opções com os nomes exatos, numeradas, como pergunta única |
| `resposta_da_base` | A entrada escolhida da tabela de respostas (seção 10) | **É conteúdo, não frase a copiar:** o narrador responde só com os fatos dela, no tom da persona, sem acrescentar fato nenhum |
| `falta` | O que o cliente pediu e a base não tem, pelo nome ("prazo", "garantia") | Diz primeiro o que tem; depois, que aquela parte não tem aqui e a equipe pode responder. Nunca estima nem aproxima |
| `repetida` (com `explicar_de_novo`) | O cliente repetiu a pergunta; a `resposta_da_base` é a mesma | Explica **de outro jeito** (outra ordem, um exemplo com os mesmos fatos, frases mais curtas), sem dizer que já respondeu, e pergunta com cordialidade se ficou alguma dúvida |
| `solicitacoes` | Cada pergunta ou pedido da mensagem, com o desfecho (respondida, com a sua `resposta_da_base`; parcial, com a `falta`; sem resposta; fora do negócio) | Responde as respondidas na ordem do cliente, recusa com cordialidade as fora do negócio e avisa as sem resposta ("sobre X, não tenho essa informação aqui"), tudo em até 2 bolhas; com `pedir_confirmacao_transferencia`, a única pergunta da fala é "posso transferir você?" |
| `conteudo_minimo` (boas-vindas, transferência, fora do horário, encerramento) | O que a mensagem precisa carregar: nome da assistente, "assistente virtual" (O1), setor, retomada, "você não precisará repetir" | Constrói a frase; **as variáveis já chegam resolvidas pela máquina** (`{cliente}`, `{setor}`, `{retomada}` nunca vão ao modelo) |
| `setor`, `retomada`, `fora_do_horario`, `assuntos` | Dados de apoio dos passos | Usa onde o passo pede |

**Toda pergunta da orientação sai do catálogo** (28/12/2026, seção 8.5): quando os passos pedem uma pergunta (`pedir_dado`, `oferecer_ajuda`, `pedir_confirmacao_transferencia`, `perguntar_assunto`, escolher uma opção), a orientação leva o **tipo de pergunta do catálogo**, e a máquina grava a expectativa com as respostas admitidas antes de enviar. O narrador redige a pergunta com as próprias palavras, mas não pode mudar o que ela pergunta nem acrescentar outra; o verificador do narrador confere que a única pergunta da fala é a do catálogo.

**Consequências na configuração.** `### BOAS-VINDAS`, `### TRANSFERENCIA`, `### FORA DO HORARIO` e `### ENCERRAMENTO` deixam de ser o texto a enviar e passam a ser o **conteúdo mínimo** daquela mensagem; a máquina resolve as variáveis e manda o sentido. A persona (`### PROMPT`) é quem dá a forma.

**Consequências no prompt do narrador.** O prompt **ensina a compor a partir de cada campo**: o que fazer com `motivo`, como dizer por que precisa do dado, como apresentar opções, como responder só com a `resposta_da_base`. Os exemplos mostram **dados variados e respostas variadas**, para ensinar o caminho, não a frase, e são marcados como ilustrativos. Frase pronta no prompt é copiada; por isso a medição (seção 4.4) conta cópia de frase e o validador recusa fala que mostra bastidor.

**Variação e garantia.** O narrador varia as palavras pela orientação e pelos exemplos variados; o conteúdo é garantido pelo verificador de saída (seção 3.2). Temperatura não é parâmetro do narrador (seção 3.2).

**Prova.** Na rodada da seção 4.4: cópia de frase perto de zero, tom na régua, movimento 100%; e, no teste de mesa da Etapa 0, a mesma orientação com dois `### PROMPT` diferentes produz falas diferentes no tom e iguais no conteúdo (regra 3 da seção 11).

