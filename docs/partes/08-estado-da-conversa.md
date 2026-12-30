> Parte do [Framework Chatbot](https://github.com/mathpr9-code/framework-chatbot). Gerada do `FRAMEWORK.md`, o documento único: edite lá, não aqui.

## 8. Estado da conversa, por assunto (revisto em 28/12/2026)

**A partir da 2.13 a conversa é gerenciada por assuntos.** A conversa guarda o **assunto ativo**, a **última fala enviada** e a **expectativa aberta**; cada assunto guarda a **situação**, as **pontas** e os **fatos já ditos**. As posições abaixo continuam, mas são a posição do **assunto ativo**, e a pergunta aberta passa a ser a **expectativa** (seção 8.5). O modelo do estado, a ligação, a árvore, o catálogo, as guardas e o registro estão nas seções 8.3 a 8.8. A tabela de colunas abaixo é a da 2.12; quem migra um projeto aberto segue a ordem da seção 8.8, com replay antes.

```json
{
  "versao": 7, "assunto_ativo": "A1",
  "assuntos": [
    {"id": "A1", "tipo": "Segunda via do boleto", "situacao": "ativo", "posicao": "coletando_dado",
     "pontas": [{"id": "P1", "campo": "CPF", "situacao": "aberta"}], "fatos_ditos": []},
    {"id": "A2", "tipo": "Cancelamento", "situacao": "aberto", "ligacao": "ancora"},
    {"id": "A3", "tipo": null, "situacao": "para_equipe", "lacuna": "sem_tipo", "trecho": "vocês fazem festa infantil?"}
  ],
  "ultima_fala": "<texto enviado>",
  "expectativa": {"id": "E4", "tipo": "coleta", "campo": "CPF", "assunto": "A1", "expira_em_turnos": 2}
}
```

Situações do assunto: `aberto` → `ativo` → `resolvido`; desvios `aguardando_cliente` (há expectativa aberta nele) e `para_equipe` (assunto de transferência, lacuna de cobertura, limite de esclarecimento ou pedido de pessoa). Situações da ponta: `aberta` → `respondida`; desvios `a_esclarecer` (a resposta muda com algo que o cliente não disse) e `sem_dado` (lacuna, ou parte que falta). Expectativa: `aberta` → `cumprida`; desvios `substituida` (o cliente trouxe outra coisa) e `expirada`.

De-para da 2.12: `posicao` → posição do assunto ativo; `pergunta_aberta` → `expectativa`; `solicitacoes` → assuntos e pontas (cada solicitação é uma ponta do assunto a que foi ligada); `ultima_resposta` → `fatos_ditos` do assunto; `assunto` → assuntos com `tipo`.

Colunas da 2.12, uma linha por ticket, em Postgres (`chatbot_estado`):

| coluna | uso |
|---|---|
| `ticket_id` (pk) | conversa |
| `chatbot_id` | configuração usada |
| `posicao` | Posição na máquina (lista fechada abaixo). Substitui a antiga `fase` |
| `pergunta_aberta` (jsonb) | A pergunta que o chatbot fez e espera resposta: `{ "id", "tipo", "sobre", "opcoes" }`. Tipos: `dado`, `sim_nao`, `opcoes`, `assunto`, `mais_algo` ("posso ajudar em algo mais?"). Sem pergunta aberta, resposta curta não dispara ação (O12) |
| `solicitacoes` (jsonb) | Cada pergunta ou pedido do cliente e o desfecho, decidido pela máquina: `[{ "texto", "desfecho", "entrada_id", "turno" }]`, com desfecho `respondida`, `parcial` (com o que falta), `sem_resposta`, `fora_do_negocio`, `assunto`, `aguardando_confirmacao` ou `transferida`. É o que a máquina sabe a cada turno: o que já respondeu, o que não respondeu e o que falta. Vai inteira para a nota na transferência (03/12/2026) |
| `ultima_resposta` (jsonb) | Entrada da tabela de respostas usada no último turno: `{ "entrada_id", "turno" }`, derivada de `solicitacoes`. A repetição é contada em `fatos_ditos` do assunto: a pergunta, a resposta e quantas vezes (seção 8.4) |
| `humano_atendendo` (bool) | Um atendente assumiu o ticket. Com `true`, nada sai do chatbot |
| `campos` (jsonb) | `{ "<id_campo>": valor }` — para opção, o valor é o ID da opção (lista de IDs em múltipla opção) |
| `campo_pendente` | ID do campo perguntado e ainda não respondido |
| `tentativas_campo` | reparos seguidos do mesmo dado (no 3º inválido → transfere, regra 4 da seção 9) |
| `setor_sugerido` | (fora de uso desde o T3a: o setor vem só da tabela assunto → setor) |
| `assunto` | nome do assunto identificado (vazio até a conversa deixar claro) |
| `dados` (jsonb) | `{ "<nome do dado>": valor }` dos dados do catálogo que não têm campo na Desk (vão só para a nota) |
| `turno` | contador |
| `sem_progresso` | turnos seguidos sem dado novo |
| `ultimo_movimento` | último movimento |
| `motivo_transferencia` | regra que disparou |

O índice da busca (entradas, vetores e a versão das informações, seção 10.1) não é estado da conversa: fica em tabelas próprias, por empresa e chatbot, e é refeito quando as informações mudam.

**Posições** (lista fechada, igual para todos os clientes; a antiga `fase` vira posição assim: `abertura` → `abertura`; `coletando` → `identificando_assunto`, `coletando_dado`, `escolhendo_opcao` ou `oferecendo_ajuda`; `transferido` → `transferida`; `encerrado` → `encerrada`):

| Posição | O que se espera do cliente | Pergunta aberta | No serviço (T1, 30/11) |
|---|---|---|---|
| `abertura` | Primeira fala; dizer o que precisa | nenhuma | existe |
| `identificando_assunto` | Dizer o assunto, quando não ficou claro | `assunto` | existe |
| `coletando_dado` | O dado da pergunta aberta | `dado` | existe |
| `escolhendo_opcao` | Uma das opções numeradas (campo de opção, ou a unidade ou o tipo que muda a resposta) | `opcoes` | existe |
| `aguardando_confirmacao` | Sim ou não: quando o assunto pede confirmação dos dados (passo 0.5), ou quando a IA pergunta "posso transferir você?" porque alguma solicitação ficou sem resposta (03/12/2026) | `sim_nao` (com o `sobre` dizendo o que se confirma) | existe (confirmação da transferência); a confirmação dos dados do passo 0.5 fica para quando um caso pedir |
| `oferecendo_ajuda` | Responder "posso ajudar em algo mais?": depois de uma dúvida respondida, com a coleta do assunto concluída (antes de transferir) ou quando o cliente nega a transferência | `mais_algo` | existe |
| `transferida` | Nada; o ticket é da equipe | nenhuma | existe |
| `encerrada` | Nada; mensagem nova abre conversa nova | nenhuma | existe |

### 8.1 Tabela de transições (fixa, igual para todos os clientes)

A posição só muda por evento aceito nesta tabela. Evento fora da tabela é recusado, a posição não muda e o movimento vira `clarify` (ou reparo). Nenhum texto do modelo muda a posição. Mudar esta tabela é mudança do framework: desenho, aprovação, ADR do serviço, casos e `rodar_casos.py` antes e depois.

| Posição | Evento aceito | Vai para |
|---|---|---|
| `abertura` | informou o assunto | `coletando_dado` (primeiro dado do assunto); assunto sem dados a pedir: `oferecendo_ajuda` ("algo mais?" antes de transferir), ou `transferida` se o assunto é de reclamação |
| `abertura` | assunto não ficou claro | `identificando_assunto` |
| `abertura` ou `identificando_assunto` | pedido que não bate com nenhum assunto configurado | `transferida` para o setor geral, com o pedido na nota |
| `identificando_assunto` | informou o assunto | `coletando_dado`; assunto sem dados: `oferecendo_ajuda`, ou `transferida` se é de reclamação |
| `coletando_dado` / `escolhendo_opcao` | informou o dado válido / escolheu uma opção da lista | próximo dado do assunto (`coletando_dado` ou `escolhendo_opcao`); com a coleta concluída, `oferecendo_ajuda`: antes de transferir, a IA pergunta se pode ajudar em algo mais (a transferência nunca é presumida logo depois de um dado) |
| `abertura` ou `identificando_assunto` | informou um dado junto com o assunto ("2ª via do boleto, meu CPF é …") | o dado é aceito com o assunto; a posição segue o próximo dado que ainda falta (o dado sozinho não muda a posição) |
| `coletando_dado` / `escolhendo_opcao` | dado inválido ou opção fora da lista | mesma posição e mesma pergunta; `tentativas_campo` +1; no 3º → `transferida` |
| `coletando_dado` / `escolhendo_opcao` | resposta curta ("sim", "ok", "isso"…) que não responde à pergunta de dado ou de opções | **recusada**: fica gravada como fala do cliente, nunca como valor do dado; mesma posição e mesma pergunta, explicando com cordialidade para que o dado é preciso. "Não" para dado obrigatório: explica que o dado é necessário |
| `coletando_dado` / `escolhendo_opcao` | pulou dado opcional (inclusive "não" ou "não sei") | próximo dado |
| `encerrada` | mensagem nova no mesmo ticket | `abertura`: atendimento novo, do zero (ticket novo já começa do zero) |
| `aguardando_confirmacao` | confirmou | `transferida` para o setor do assunto |
| `aguardando_confirmacao` | negou ou corrigiu um dado | `coletando_dado` (o dado a corrigir) |
| `oferecendo_ajuda` | trouxe um assunto | `coletando_dado` ou `identificando_assunto` |
| `oferecendo_ajuda` | não precisa de mais nada (lido no contexto: "não", "só isso", "pode passar", "obrigado"…) | com o assunto coletado: `transferida` para o setor do assunto, com a nota; sem assunto em andamento: `encerrada` (despedida e nota, sem transferir) |
| qualquer, menos `aguardando_confirmacao` (seção 8.2) | mudou de assunto | os dados já dados ficam; segue para o próximo dado do assunto novo (assunto novo sem dados: `oferecendo_ajuda`) |
| qualquer | fez uma dúvida **com** entrada na tabela de respostas | **mesma posição**: responde pela entrada e mantém a pergunta aberta; se a coleta já terminou, responde e pergunta se pode ajudar em algo mais (`oferecendo_ajuda`) |
| qualquer | repetiu uma pergunta já respondida | segunda vez → **mesma posição**: explica de outro jeito e pergunta se ficou dúvida; terceira → `transferida` (30/12/2026) |
| qualquer | a resposta muda com algo que ele não disse (a unidade, o tipo) | `escolhendo_opcao`: pergunta, com as opções da base; a escolha volta à dúvida (30/12/2026) |
| qualquer viva | uma solicitação respondida **em parte** (30/12/2026) | `aguardando_confirmacao`: diz o que tem, nomeia o que falta e pergunta "posso transferir você?" |
| qualquer | uma solicitação só, **sem** entrada, sem assunto em andamento | `transferida`, com a dúvida na fala e na nota (O3) |
| qualquer viva | uma solicitação **sem** entrada, com um assunto em andamento de turnos anteriores (03/12/2026, CB-009) | `aguardando_confirmacao`: avisa o que não tem e pergunta "posso transferir você?" |
| qualquer viva | mais de uma solicitação, e alguma sem entrada (`solicitacoes_parciais`, 03/12/2026) | `aguardando_confirmacao`: responde as que sabe, avisa as outras e pergunta "posso transferir você?" |
| `aguardando_confirmacao` (sobre a transferência) | confirmou | `transferida` para o setor do assunto em andamento (ou da pessoa pedida, ou o geral), com todas as solicitações na nota |
| `aguardando_confirmacao` (sobre a transferência) | negou | `oferecendo_ajuda`; as solicitações sem resposta ficam no estado e vão à nota do fim |
| qualquer | pergunta fora do negócio | **mesma posição**: recusa curta, com cordialidade, sem transferir |
| qualquer | pediu pessoa ou reclamou do atendimento, com o motivo conhecido (assunto ou pedido) ou setor regulado | `transferida` |
| qualquer | pediu pessoa ou reclamou do atendimento, sem o motivo | `identificando_assunto`: a IA pergunta o motivo uma vez; com o motivo → setor do assunto; insistiu ou continuou sem motivo → `transferida` para o setor geral |
| qualquer | pediu uma pessoa pelo nome (03/12/2026) | a mesma regra do motivo; depois → `transferida` para o setor da pessoa, com o usuário; nome fora de `### USUARIOS` → setor do assunto do motivo (sem assunto, o geral), com o nome na nota |
| qualquer | 3 turnos seguidos sem avanço | `transferida` |
| qualquer, menos `transferida` | conversa parada além do prazo de expiração (O11; padrão 24 h desde a última mensagem) | `abertura`: do zero (posição, dados, contadores e histórico), com boas-vindas |
| qualquer | humano assumiu | `transferida`; nada é enviado |
| qualquer | quer encerrar | `encerrada` |
| qualquer | mensagem acima do teto de tamanho (O9; 5.000 caracteres) | `transferida` sem interpretar a fala: a mensagem **nunca é cortada**, a equipe lê inteira no histórico e a nota avisa; os modelos só veem o aviso do tamanho |
| qualquer | passou do teto de turnos no ticket (O9; 30) | `transferida`, motivo `limite_turnos` |

A ordem fixa da seção 9 (e as 15 regras de `docs/maquina.md`) continua valendo para escolher o movimento; ela passa a ler a posição desta tabela em vez de deduzi-la.

**Na implementação (T4, 30/11/2026):** a tabela é dado no código (`app/transicoes.py`), testada linha a linha sem modelo. Cada turno diz qual evento levou à posição nova, e a máquina confere a transição contra a tabela: o `diagnostico` mostra o `evento`, o `evento_recusado` e `fora_da_tabela`, e a suíte garante que nenhum caso sai da tabela. As linhas de dado junto com o assunto, de resposta curta, de pular opcional em lista e de `encerrada` → `abertura` entraram em 30/11/2026, aprovadas uma a uma.

### 8.2 Schema do extrator e regras sem LLM

**Desde a 2.13 o schema do extrator é um só, em toda posição** (28/12/2026): trechos com ato e menções (seção 8.3). O que muda com a posição não é o que o extrator pode devolver, e sim a **lista fechada** que a ligação monta e as **respostas admitidas pela expectativa** (8.5). Até a 2.12 havia um schema por posição; em `aguardando_confirmacao`, por exemplo, "iniciar outro assunto" não era aceito. Agora o trecho é sempre traduzido, e é a guarda (8.6) que decide o que ele pode mudar.

As **regras sem LLM** rodam antes do extrator:

| Pergunta aberta | Regra |
|---|---|
| `confirmacao_transferencia`, `confirmacao_dados`, `check_de_fechamento` | As formas conferidas **daquele tipo de pergunta** no catálogo (seção 8.5), mais as formas próprias do cliente (passo 0.5); nunca uma lista global de "sim" e "não", porque o efeito está gravado na expectativa |
| `escolha` | "2", "a segunda", o texto exato da opção (sem acento e sem maiúscula), ou abreviação e erro de digitação que combinem com uma só opção (sem negação e sem palavras a mais), casado com as opções da expectativa. A IA mostra as opções numeradas na ordem da configuração. Ambíguo ou nenhuma: vai ao extrator e à ligação (seção 8.3) |
| `coleta` | Parser do catálogo de dados (CPF, CNPJ, telefone, e-mail, CEP, data), com validação, só quando a mensagem é apenas o dado (aceita "meu CPF é …"); dado junto com outra coisa: o extrator lê a sentença inteira |
| Botão ou lista do WhatsApp | O id do botão é o evento |

Se a regra resolveu, o extrator não roda e o registro do turno anota isso.

### 8.3 Ligar: do trecho ao assunto (decisão de 28/12/2026)

A ligação é o segundo passo do Interpretar e é código. Recebe os trechos conferidos (F4), o estado e o pacote do cliente, e devolve, para cada trecho, um alvo e uma prova. As regras rodam em ordem; a primeira que casa decide:

| # | Regra | Âncora (prova) | Resultado |
|---|---|---|---|
| A1 | Termo de um assunto (`termos:` em `### ASSUNTOS`, seção 4.1.1) escrito no trecho | O termo | Assunto aberto do mesmo tipo, se houver; senão, assunto novo |
| A2 | A expectativa é de escolha e o trecho traz a opção (texto, número ou ordinal); ou é de coleta e o parser lê o campo esperado | A opção ou o valor do parser | Resposta à expectativa |
| A3 | O trecho é uma forma conferida para aquele tipo de pergunta (catálogo, seção 8.5) | A forma | Resposta à expectativa |
| A4 | Ato `pede_humano`, com o nome de uma pessoa de `### USUARIOS` ou um termo de pedido de pessoa ("atendente", "falar com alguém") | O nome ou o termo | Pedido de pessoa; sem nome nem termo, fica para o A6 |
| A5 | Informação ou correção sem termo | "Segue" o trecho anterior da mesma mensagem, ou o parser com o assunto da expectativa | Complemento do assunto (valor de campo, detalhe) |
| A6 | Sobrou | Nenhuma | O **apontador** escolhe um id da lista fechada do turno (expectativa com a resposta, assunto aberto ou assunto do pacote) ou nenhum. **Marca não conferida** |

**Lista fechada.** Montada pelo código no Carregar contexto (F3): a expectativa aberta com as respostas que admite, os assuntos abertos e os assuntos de `### ASSUNTOS`, cada um com um rótulo. Quanto menor a lista, menos o apontador erra.

**Contrato do apontamento** (saída do apontador, só para os trechos que sobraram):

```json
{"apontamentos": [{"trecho": "t2", "alvo": "Segunda via do boleto"},
                  {"trecho": "t3", "alvo": "E4", "resposta": "aceitou"},
                  {"trecho": "t4", "alvo": null}]}
```

**F4b.** O código confere: alvo na lista, resposta admitida pela expectativa; fora disso, nenhum.

**O que a marca não conferida pode e não pode** (regra de corte): pode abrir ponta e responder, com a fala dizendo o que foi entendido ("sobre a segunda via do boleto, …"), para o cliente corrigir; **nunca fecha assunto, nunca transfere, nunca coleta dado de assunto não confirmado, nunca executa**. Trecho de pedido ou pergunta que ficou em nenhum é lacuna de cobertura (8.4). Marca que o cliente confirmou no turno seguinte vai para a fila de revisão; aprovada, a palavra entra nos termos do assunto.

### 8.4 A árvore por assunto (Investigar, decisão de 28/12/2026; responder com o que tem, 30/12/2026)

O Investigar recebe os trechos ligados e, do estado, os assuntos, as pontas e os fatos ditos. É código e trabalha como uma árvore: um nó por assunto, uma ponta por coisa a resolver dentro dele. Para cada assunto, nesta ordem:

| Pergunta | Contra o que confere | Se não |
|---|---|---|
| É do meu escopo? | O assunto está em `### ASSUNTOS`, ou o trecho é pergunta sobre o negócio | Pergunta de fora do negócio: recusa curta (O3) |
| Tenho o que fazer com ele? | A linha do assunto: responder pela base, coletar (`pedir:`) e transferir ao setor | **Lacuna de cobertura**: alerta e assunto `para_equipe` |
| Que informação eu tenho? | A **busca** (seção 10.1) nas respostas em dia da base (seção 10.2), com o trecho da pergunta. Resposta vencida não é candidata | Sem candidato: lacuna de cobertura (`sem_dado`) |
| Qual responde ao que foi perguntado? | O **Investigar escolhe**: nota do reranker, código ou número exato, atributo pedido no trecho (horário, preço, prazo). A primeira da busca entra sempre; outra, só se o cliente a citou pelo nome ou pediu o bloco inteiro | Nenhuma clara: lacuna de cobertura |
| Tenho tudo o que foi pedido? | O atributo pedido (preço, prazo, horário, endereço, telefone, garantia, pagamento) contra o texto da entrada; se falta, um bloco próprio da base ("Garantia") | **Parcial:** diz o que tem, nomeia o que falta e pergunta se pode transferir |
| A resposta muda com algo que ele não disse? | As entradas do mesmo tema, com o parêntese do título ("Horário (Centro)", "Horário (Shopping)"), contra o que o cliente já disse na conversa | Ponta `a_esclarecer`: pergunta, com as opções que a base tem |
| Já respondi isso? | `fatos_ditos` do assunto: a mesma pergunta com a mesma resposta | Segunda vez: a mesma resposta, marcada para ser explicada de outro jeito. Terceira: o assunto vai para a equipe |
| O que falta neste assunto? | Pontas abertas (dados do `pedir:` ainda vazios, dúvidas) | O assunto continua ativo |

O Investigar pergunta à base o que existe sobre o assunto e cruza com o que o cliente pediu; não pergunta só se o dado pedido existe.

**Responder com o que tem (decisão de 30/12/2026).** Substitui duas regras: "não repete" (28/12) e "mesma entrada do turno anterior: transfere" (03/12).
- **Falta uma parte.** "Qual o preço e o prazo da trena?", e a base só tem o preço: o chatbot diz o preço, diz que o prazo não tem aqui e pergunta se pode transferir. A parte que falta é lacuna de cobertura e vai na nota.
- **Pergunta de opção só quando muda a resposta.** Se o que o cliente não disse não muda nada, ou se ele já disse, responde direto. As opções saem da **base em dia**, nunca do que a busca trouxe: se a busca só achou o horário do Centro, o do Shopping existe do mesmo jeito. Opção sem dado não é oferecida. Uma pergunta por vez.
- **Pedido amplo vira resposta,** com até três itens; o resto sai quando ele perguntar. O chatbot não devolve uma lista perguntando o que ele quer saber.
- **Pergunta repetida.** Quem repete provavelmente não entendeu a primeira explicação; não é lacuna. É repetida a pergunta com o mesmo pedido e a mesma resposta, ainda que com outras palavras do mesmo atributo ("quanto custa", "qual o valor"). "Abre sábado?" e depois "e domingo?" são duas perguntas, mesmo que a resposta seja o mesmo bloco.
- **Nada é dito fora da base:** nem o preço parecido, nem o prazo "de costume", nem o próximo passo que não está escrito.

O código pronto está em `modelos/execucao/app/investigar.py`, com um caso por situação em `tests/casos/investigar/` (CB-009 e CB-017 a CB-031).

Regras:
- **Só um assunto fica ativo**; os outros ficam abertos, na ordem do cliente, e são anunciados ("depois vejo o cancelamento com você"). Dúvida no meio do assunto ativo vira ponta nele.
- A resposta à expectativa é aplicada antes da árvore, **só com ligação conferida**: preencher o campo, fechar o assunto, aceitar a transferência.
- Cada dado do `pedir:` é uma ponta; o valor só entra pelo parser, e um valor corrigido substitui o anterior.
- **Lacuna de cobertura** (assunto sem linha, sem ação ou sem dado): o trecho, o assunto mais próximo e o turno vão para a tabela de alertas; o cliente recebe aviso honesto ("não tenho essa informação aqui; a equipe vai ver isso com você"); o assunto vai para a equipe. Lacuna repetida (o mesmo assunto três vezes em 7 dias) abre revisão: entrada nova nas informações do negócio, termo novo ou destino. Não se confunde com o dado que falta pedir ao cliente.
- **Nada do que a árvore marca vem do modelo:** ponta só muda por entrada da base ou valor do parser. O extrator não escolhe a entrada da base (decisão de 28/12/2026); embedding e reranker ordenam, e o código escolhe.

### 8.5 Catálogo de perguntas, expectativa e formas conferidas (decisão de 28/12/2026)

Toda pergunta que sai para o cliente, de qualquer autor (narrador, atendente pelo chatbot, mensagem automática), vem deste catálogo e é gravada como **expectativa** antes do envio, com as respostas que admite e o efeito de cada uma. O catálogo é do framework, igual para todos os clientes:

| Tipo | Quando | Respostas admitidas → efeito | Formas conferidas (todas, sem acento e em minúsculas) |
|---|---|---|---|
| `coleta` | Pedir um dado do `pedir:` | valor do parser → preenche a ponta; "não sei", "não tenho" → opcional pula, obrigatório explica por que precisa | o parser do dado; "nao sei", "nao tenho", "agora nao" |
| `escolha` | Opções numeradas (campo de opção, assunto, ponta `a_esclarecer`) | opção → abre ou preenche | número, ordinal ("a segunda"), texto exato, abreviação única |
| `check_de_fechamento` | "Posso ajudar em algo mais?" ao fim de um assunto; "ficou alguma dúvida?" depois de explicar de novo | `nada_mais` → fecha o assunto (e anuncia a equipe, se ele é dela); `faltou_algo` → pergunta o que faltou | `nada_mais`: "nao", "so isso", "era isso", "obrigado", "ok", "pode passar"; `faltou_algo`: "sim", "faltou", "tem mais", "e tambem" |
| `confirmacao_transferencia` | "Posso transferir você?" | `aceitou` → transfere; `recusou` → mantém e volta ao check | `aceitou`: "sim", "pode", "ok", "tudo bem", "pode sim", "claro"; `recusou`: "nao", "ainda nao", "espera" |
| `confirmacao_dados` | Confirmar os dados antes de transferir, quando o assunto pede | `aceitou` → segue; `corrigiu` → refaz a ponta | `aceitou`: "sim", "isso", "correto"; `corrigiu`: valor novo pelo parser |
| `motivo` | Pedido de pessoa ou reclamação sem motivo | trecho com termo de assunto → abre o assunto; insistiu → transfere para o setor geral | — (ligação pelo A1 ou pelo A4) |

Regras:
- **Pergunta de duplo sentido não entra.** Se duas respostas opostas levam à mesma saída, ou a mesma palavra é resposta de dois efeitos opostos na mesma pergunta, a pergunta é reescrita. "Quer que eu transfira ou prefere continuar?" não entra: "sim" responderia às duas coisas.
- **A mesma palavra tem efeitos diferentes em perguntas diferentes**, porque o efeito está gravado na expectativa, não na palavra: "ok" depois do check fecha o assunto; "ok" depois de "posso transferir você?" transfere (CB-012, CB-013). Nunca há lista global de "sim" e "não".
- **Sem expectativa aberta, resposta curta não dispara ação** (O12): fica gravada como fala do cliente.
- **Formas do cliente:** o passo 0.5 pode acrescentar formas do público ("bora", "fechou") a um tipo de pergunta. Forma nova que o cliente confirmou no turno seguinte entra na fila de revisão e, aprovada, no catálogo daquele tipo.
- **Botão ou lista do WhatsApp**, quando a conexão permite: o id volta pronto e é âncora (A2).
- A expectativa expira em 2 turnos, ou quando o cliente traz outra coisa (`substituida`); a pendência do assunto continua.

### 8.6 Transições com guarda T0 a T8 (decisão de 28/12/2026)

A guarda é conferida **no estado**, nunca na leitura. As guardas do porte P são numeradas T0 a T8 (os portões G1 a G5 são os de hospitalidade, seção 11.3):

| Guarda | Transição | Condição conferida |
|---|---|---|
| T0 | Cortesia sem expectativa ("obrigado" solto) | Gravada; sem efeito no estado |
| T1 | Ponta `aberta` → `respondida` | Entrada da base escolhida pelo Investigar, gravada em `fatos_ditos` antes do envio |
| T2 | Pergunta → ponta `a_esclarecer` | Duas ou mais entradas do mesmo tema, com respostas diferentes, e o cliente não disse qual; a pergunta de escolha sai do catálogo com as opções da base |
| T3 | Assunto `ativo` → `resolvido` | Nenhuma ponta aberta **e** `check_de_fechamento` respondido `nada_mais` por ligação conferida; pergunta ou pedido no mesmo turno vence o fecho |
| T4 | Coleta do assunto | Um dado do `pedir:` por vez; valor só pelo parser; dado corrigido substitui o anterior |
| T5 | Anúncio da transferência ("posso transferir você?", "vou passar para o Financeiro") | Nenhum assunto da IA aberto e há assunto `para_equipe` |
| T6 | Transferência | Aceite registrado na expectativa `confirmacao_transferencia` por ligação conferida; ou T6b: pedido explícito de pessoa (A4), com o motivo da regra 2 da seção 9; ou assunto marcado `abertura: reclamacao` com os dados coletados; ou não há nada a dizer: solicitação única sem resposta e sem assunto em andamento (regra 3 da seção 9) ou terceira vez da mesma pergunta |
| T7 | Encerramento | Nenhum assunto aberto e nenhum para a equipe |
| T8 | Limite de esclarecimentos | Três esclarecimentos seguidos sem avanço, ou o 3º dado inválido → para de perguntar e transfere |

Regras: um assunto ativo por vez; assunto `aberto` → `ativo` só sem outro ativo, na ordem do cliente; **marca não conferida nunca satisfaz T3, T6 nem T4**; os limites do O9 (mensagem longa, turnos) e a expiração do O11 continuam antes de tudo; a tabela de transições (8.1) segue valendo para a posição do assunto ativo, e cada linha dela passa a citar a guarda que a autoriza.

### 8.7 Registro do turno e Langfuse Cloud (decisão de 28/12/2026; O18)

**Registro do turno, só de acréscimo.** Cada turno grava uma linha, nunca reescrita: a mensagem, a tradução bruta e a verificação F4, as ligações (trecho, alvo, âncora ou marca), o efeito da expectativa, a árvore por assunto (o que a busca trouxe e o que o Investigar escolheu), a guarda que decidiu, a agenda antes e depois, a orientação, a fala enviada (com `fala_de`: narrador, cache ou reserva; `chave_da_fala` e `custo_da_fala`, seção 7.2) e a expectativa gravada. O turno é uma função: estado anterior mais mensagem (com a tradução e os apontamentos gravados) dá o estado novo; por isso o **replay** refaz a decisão sem chamar modelo. Cada evento leva a versão esperada do estado; versão diferente da lida no início do turno não grava nem envia (F5). Os mesmos `conversa_id` (o ticket) e `turno_id` estão no banco, no Langfuse e na tabela de alertas.

**Langfuse Cloud, obrigatório** (não self-hosted; um projeto por cliente; plano conforme o volume):

| Chatbot | Langfuse | Como |
|---|---|---|
| Conversa (ticket) | Sessão | `session_id` = `conversa_id` |
| Turno | Trace `turno` | id = `turno_id`; `user_id` = contato pseudonimizado; tags: `agente_id` (o slug do cliente), canal, versão do serviço |
| Etapa | Observação | `carregar_contexto`, `traduzir` (generation), `ligar` (com o `apontar` como generation, quando roda), `investigar` (com a busca), `decidir`, `redigir` (generation), `verificar_redacao`, `enviar` |
| Registro do turno | `metadata` | A tradução na `traduzir`, as ligações na `ligar`, a árvore e as lacunas na `investigar`, a guarda na `decidir`, a agenda antes e depois no trace; dado pessoal mascarado |

**Os oito scores, gravados pelo código** (com `ScoreConfig` criado no projeto antes do primeiro cliente): `traducao_reprovada` (F4), `marca_nao_conferida` (quantas no turno, F4b), `lacuna_cobertura` (`sem_tipo`, `sem_dado`, `nenhuma`), `redacao_reprovada` (F8), `guarda` (T0 a T8), `resolvida_sem_humano` (sessão), `feedback_cliente` (sessão, se o canal der o sinal) e `leitura_correta` (revisão humana pela fila de anotação). Nenhum vem de juiz LLM.

**Prompts com rótulo.** Os prompts do extrator, do apontador e do narrador vivem no Langfuse e são buscados pelo rótulo `production`; `production` e `staging` são rótulos protegidos; promover ou voltar uma versão é mover o rótulo; o prompt de reserva no repositório é a última versão aprovada, igual à do Langfuse; o trace registra a versão usada.

**Datasets e juiz.** O gold set do cliente vive como dataset (um item por turno, com a tradução e a ligação esperadas); cada versão de prompt ou de modelo roda como experimento contra ele (anexo 4.4.1). Juiz LLM só na redação (tom, piso de hospitalidade, fidelidade à orientação), em amostra, calibrado contra rótulo humano. Trace com score negativo vai para o dataset e para a fila de anotação.

**Alertas** (além dos de sempre): lacuna de cobertura repetida (o mesmo assunto três vezes em 7 dias → revisão); taxa de marca não conferida acima do normal da semana (→ termos); **volume para aprendizado** por `agente_id` (2 mil turnos com `leitura_correta` anotada, ou 90 dias de produção → abrir a decisão de fine-tuning com o dataset do cliente).

**A partir do n8n:** não há integração nativa de tracing; as chamadas de modelo chegam pela OpenRouter com Broadcast, e o serviço grava o trace do turno, as observações e os scores pela API pública, com os ids do registro.

Fontes (consultadas em 28/12/2026): [Langfuse — Data model](https://langfuse.com/docs/observability/data-model.md), [Scores data model](https://langfuse.com/docs/evaluation/scores/data-model.md), [Prompt version control](https://langfuse.com/docs/prompt-management/features/prompt-version-control.md), [Caching](https://langfuse.com/docs/prompt-management/features/caching.md), [LLM-as-a-Judge](https://langfuse.com/docs/evaluation/evaluation-methods/llm-as-a-judge.md), [n8n integration](https://langfuse.com/integrations/no-code/n8n.md).

### 8.8 Migração de um chatbot aberto para o modelo por assuntos

Nada vai ao cliente em produção antes de testado e auditado. A ordem:
1. **Registro e Langfuse primeiro** (O18): o turno passa a gravar a tradução, a leitura e a decisão no formato da seção 8.7, ainda com a máquina antiga.
2. **Termos e catálogo:** `termos:` em cada linha de `### ASSUNTOS` (seção 4.1.1); o parser aceita e confere (CB-016).
3. **Núcleo novo sem modelo:** estado por assunto, ligação, árvore, catálogo e guardas, com os casos TUR e CB-010 a CB-041 verdes na suíte, com a tradução dada.
4. **Replay:** as conversas registradas do cliente passam de novo pelo núcleo novo, fora do ar e sem modelo; cada movimento que mudou vira caso antes de seguir, e turno pulado reprova (anexo 4.4.1 D).
5. **Extrator e apontador novos**, com rodada antes e depois (seção 4.4) e medição da tradução (anexo 4.4.1).
6. **Base de teste, piloto e go-live**, como na Etapa 0, com a auditoria do commit aprovada (seção 15.3).

