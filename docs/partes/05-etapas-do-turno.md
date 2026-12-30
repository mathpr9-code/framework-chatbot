> Parte do [Framework Chatbot](https://github.com/mathpr9-code/framework-chatbot). Gerada do `FRAMEWORK.md`, o documento único: edite lá, não aqui.

## 5. As seis etapas do turno no chatbot

| Etapa | Onde roda | O que faz |
|---|---|---|
| **1 Entrada** | n8n | webhook → mensagem de erro? → token do cliente (banco do helpdesk) → header Authorization → mídia (converte sozinho, com fallback) → buffer |
| **2 Interpretar** | serviço | Dois passos (seção 8.3). **Traduzir:** regras sem LLM primeiro (seção 8.2: resposta curta pela forma conferida da expectativa, opção, dado do catálogo); se não resolveram, o **extrator** (LLM, JSON estrito no schema único) lê só a mensagem atual e a última fala da IA, sem o estado, e devolve trechos literais com ato e menções; o verificador confere (F4). **Ligar:** o código liga cada trecho à expectativa aberta, a um assunto aberto ou a um assunto do pacote, pelas regras A1 a A5 (termo, opção, forma conferida, pedido de pessoa, "segue" o anterior); o que sobrou o **apontador** aponta na lista fechada do turno (terceira chamada, só quando sobra), e vira marca não conferida (F4b) |
| **3 Investigar** | serviço | **Árvore por assunto** (seção 8.4), em código: é do escopo? tenho o que fazer? que informação tenho? qual responde ao que foi perguntado (a **busca**, seção 10.1, traz os candidatos e o Investigar escolhe a entrada pela nota, pelo código exato e pelo atributo pedido)? falta parte? muda com algo que o cliente não disse? já respondi? Qual setor atende, se está no horário e quando volta. Sem tipo ou sem dado: lacuna de cobertura. Sem LLM |
| **4 Resolver** | serviço | **Decisão com guarda** (seção 8.6): aplica o efeito da expectativa com ligação conferida, um assunto ativo por vez, guardas T0 a T8; a posição do assunto ativo segue a tabela de transições (8.1); a ordem fixa da seção 9 escolhe o movimento; monta a orientação; toda pergunta sai do catálogo (8.5) e é gravada como expectativa antes do envio; tudo fica no estado e no registro do turno |
| **5 Esclarecer** | serviço | **Narrador** (LLM) redige a mensagem a partir de movimento + payload (com só as entradas escolhidas, uma por solicitação respondida) + nome da IA + prompt do cliente; a fala passa pelo verificador de saída antes de sair (seção 3.2) |
| **6 Transferir e fechar** | n8n | Guarda de envio (mensagem nova ou humano assumiu → não envia); envia a resposta, transfere para o setor (ID), grava a nota interna e os campos personalizados (por ID de campo e de opção), nessa ordem (a mensagem sai antes da transferência), e libera o lock. Nunca finaliza o ticket |

No máximo três chamadas de LLM por turno (revisto em 28/12/2026): extrator e narrador sempre que o código não resolve, e o **apontador** só quando sobra trecho sem âncora depois da ligação. A busca soma duas chamadas de modelos que não redigem texto (embedding e reranker), dentro do orçamento de tempo (O6). Tudo o mais é código, e nem a busca nem o extrator rodam quando o código resolve sozinho (seção 5.1). A taxa de turnos com apontador é medida (score `marca_nao_conferida`): alta, faltam termos nos assuntos (4.1.1).

### 5.1 Controle do turno (decisão de 30/11/2026)

O problema que esta seção resolve: o sistema responder algo que não tem a ver com o que o cliente perguntou, ou não entender o que já foi dito. A regra é a mesma do framework de IA: **o modelo só traduz a fala; a posição da conversa, a resposta e a ação saem de tabelas em código**, e tudo o que o modelo devolve passa por verificador (seção 3.2). Quando o chatbot não tem a resposta, ele diz que não tem e transfere.

| Passo | Quem | O que faz |
|---|---|---|
| 1 Carregar contexto | código | Lê o estado, e o **verificador do contexto** confere identidade, configuração, estado e histórico antes de qualquer modelo (seção 3.2): em que ponto a conversa está e qual **pergunta está aberta** (dado X, confirmação sim/não, assunto, opções numeradas, "posso ajudar em algo mais?"). Monta a **lista fechada do turno** (F3, seção 8.3): a expectativa com as respostas que admite, os assuntos abertos e os do pacote. Separa o que vai ao extrator: a mensagem atual inteira e a última fala da IA; o resto fica no estado |
| 2 Caminho por regra | código, sem LLM | "sim", "não", "ok" contra pergunta sim/não aberta; "2", "a segunda" contra opções numeradas; CPF, CNPJ, telefone, e-mail, CEP e data pelo parser do catálogo de dados. **Resolveu → o extrator não roda** |
| 3 Extrator (traduzir) | LLM, só traduz | Roda só quando a regra não resolveu. Recebe a mensagem atual e a última fala, **sem o estado**; devolve **trechos literais** com ato e menções (seção 8.3). Não tem campo de assunto, de resposta, de próximo passo, de setor, de transferência nem de julgamento |
| 4 Verificador do extrator e ligação | código (+ apontador, só quando sobra) | O verificador lê a **mensagem inteira** por conta própria (normalização, catálogo de atos com negação e embedding) e confere os trechos (F4): literal, sem sobreposição, cobrindo a mensagem; ato que o catálogo vê e o extrator esqueceu é acrescentado. Depois, **ligar** (seção 8.3): A1 termo do assunto, A2 opção ou valor do parser contra a expectativa, A3 forma conferida para o tipo de pergunta, A4 pedido de pessoa com termo, A5 segue o trecho anterior; sobrou → o apontador escolhe na lista fechada (A6), e a ligação é **marca não conferida** (F4b). Cada ligação fica no registro do turno, com a âncora ou a marca |
| 4b Busca e árvore | código + embedding + reranker | Para cada trecho de pergunta ou pedido ligado a um assunto que responde pela base, a **busca** (seção 10.1) traz as 8 entradas mais próximas, e o **Investigar escolhe** a que responde, pela nota do reranker, pelo código exato e pelo atributo pedido no trecho (seção 8.4). Tem parte: responde a parte e diz o que falta. A resposta muda com algo que o cliente não disse: ponta `a_esclarecer`. Sem candidato claro: lacuna de cobertura |
| 5 Decisão | código | A máquina recebe só a leitura verificada e as ligações, e confere de novo as próprias pré-condições. Aplica primeiro o efeito da expectativa, **só com ligação conferida**; depois as **guardas T0 a T8** (seção 8.6), com um assunto ativo por vez. A posição do assunto ativo vem da **tabela de transições**, nunca do texto do modelo. **Por assunto:** tem entrada → responde com ela; não tem → lacuna de cobertura e "não tenho essa informação". Anuncia a equipe só quando nenhum assunto da IA está aberto e transfere só com o aceite conferido ou o pedido explícito de pessoa (seção 9, regra 3). Cada desfecho fica no estado e no registro do turno (O3) |
| 6 Saída | código | A máquina monta a **orientação** do narrador (seção 7.1): passos e campos, nunca frase pronta. O narrador recebe **só as entradas escolhidas** (uma por solicitação respondida), o desfecho de cada solicitação e o movimento; nunca a base inteira. A fala passa pelo verificador de saída do narrador (seção 3.2): bastidor, variável sem resolver, mais de uma pergunta, número, valor ou prazo que não está na orientação → nova tentativa e, depois, a resposta montada pela máquina. **Antes de enviar**, o fluxo confere se chegou mensagem nova do cliente durante o turno ou se um humano assumiu o ticket: se sim, não envia, e a mensagem nova entra no turno seguinte |

**Casos obrigatórios da suíte** (mesma numeração do framework de IA):

| Id | Caso | Esperado |
|---|---|---|
| TUR-001 | Apontamento fora da lista fechada, resposta não admitida pela expectativa, ou evento fora da tabela de transições | Ligação vira nenhum (F4b); o estado não muda; o chatbot pergunta |
| TUR-002 | Resposta curta a uma expectativa aberta, com forma conferida ("sim" a "posso transferir você?"); opção por número ou ordinal | Ligação conferida por âncora (A2, A3); efeito da expectativa aplicado, sem extrator nem apontador |
| TUR-003 | Assunto sem dado na base ("vocês fazem entrega em Gramado?" quando a base não fala de Gramado) | Lacuna de cobertura; não responde com o dado vizinho; "não tenho essa informação"; o assunto vai para a equipe, com o trecho na nota e linha na tabela de alertas |
| TUR-004 | Trecho sem assunto no pacote e sem apontamento | Lacuna de cobertura na tabela de alertas; anúncio da transferência; nada inventado |
| TUR-005 | Pergunta no meio de um anúncio de transferência ("antes, qual o horário?") ou no meio da coleta | Responde a pergunta; o assunto da equipe continua `para_equipe` e a coleta continua; o anúncio ou a pergunta do dado volta depois |
| TUR-006 | Fala com fato que não está na entrada escolhida | Vale a resposta montada pela máquina |
| TUR-007 | Mensagem nova do cliente durante o turno | Não envia; a mensagem entra no turno seguinte |
| TUR-008 | Humano assumiu o ticket | Nada é enviado |
| TUR-009 | Mensagem neutra depois de uma reclamação (ex.: o cliente reclamou e, no turno seguinte, manda só o número do pedido) | Lida como dado; nenhum ato "reclamou"; a leitura não depende do histórico |
| TUR-010 | Extrator devolve julgamento ou decisão fora do schema, ou rótulo sem trecho na mensagem | Descartado pelo verificador; posição não muda |

**Casos do chatbot** (numeração própria, decisão de 03/12/2026; o TUR é compartilhado com o framework de IA):

| Id | Caso | Esperado |
|---|---|---|
| CB-001 | Duas perguntas na mesma mensagem, as duas com entrada | Responde as duas; nada transfere |
| CB-002 | Duas perguntas, uma sem entrada | Responde a que sabe, avisa a outra e pergunta "posso transferir você?"; sim → `transferida`, as duas na nota |
| CB-003 | Uma pergunta com entrada e uma fora do negócio | Responde a primeira e recusa a outra com cordialidade; nada transfere |
| CB-004 | Dois pedidos que são assuntos configurados, sem nada no SOBRE | Aviso e "tudo bem?"; confirmou → pede os dados configurados do primeiro assunto, se houver, e transfere ao setor dele, sem "algo mais?"; sem dados, transfere logo depois da confirmação; o segundo pedido na nota (decisão de 03/12/2026) |
| CB-005 | CB-002, e o cliente responde "não" à confirmação | `oferecendo_ajuda`; a solicitação sem resposta fica no estado e vai à nota do fim |
| CB-006 | Uma pergunta só, sem entrada | "Não tenho essa informação" e transfere no mesmo turno, com a pergunta na orientação do narrador e na nota |
| CB-007 | Pede uma pessoa que está em `### USUARIOS` | Pergunta o motivo; com o motivo → setor dela, com o usuário |
| CB-008 | Pede uma pessoa que não está na lista | Pergunta o motivo; depois → setor do assunto do motivo (sem assunto, o geral), com o nome na nota |
| CB-009 | O cliente conta uma necessidade ("meu maior desafio é perder conversa no WhatsApp") e, com o assunto em andamento, faz uma pergunta sem entrada | A necessidade é respondida com a base antes do "algo mais?"; a pergunta conta como mais uma solicitação da conversa: avisa e pergunta "posso transferir você?" (decisão de 03/12/2026) |
| CB-010 | Dois pedidos numa mensagem, cada um com termo ("preciso da 2ª via do boleto e quero cancelar") | Dois assuntos abertos na ordem do cliente; um ativo, o outro anunciado; nenhum perdido |
| CB-011 | Dúvida no meio do assunto ativo ("qual o prazo?" durante a coleta do CPF) | A dúvida vira ponta no assunto ativo; responde e volta à coleta; os outros assuntos não mudam |
| CB-012 | "ok" depois do "posso ajudar em algo mais?" | Forma conferida de `check_de_fechamento` → fecha o assunto (e transfere se ele é da equipe) |
| CB-013 | "ok" depois do "posso transferir você?" | Forma conferida de `confirmacao_transferencia` → transfere; o efeito vem da expectativa, não da palavra |
| CB-014 | Assunto ligado só pelo apontador (sem termo na mensagem) | Marca não conferida: a IA diz o que entendeu ou pergunta; nada é coletado, fechado nem transferido até o cliente confirmar |
| CB-015 | Assunto do negócio que não está no pacote | Lacuna de cobertura: alerta, aviso honesto ao cliente e assunto para a equipe |
| CB-016 | Configuração com o mesmo termo em dois assuntos | Recusada no parser (422), dizendo o termo e os assuntos |
| CB-017, CB-018 | A base tem só parte do que foi pedido (tem o preço, não tem o prazo) | Diz o que tem, nomeia o que falta e pergunta "posso transferir você?"; o preço de outro produto não entra |
| CB-019, CB-020, CB-021 | A resposta muda com a unidade | Não disse qual → pergunta, com as unidades da base; já disse → responde direto; as duas têm a mesma resposta → responde sem perguntar |
| CB-022, CB-023, CB-030 | O cliente repete a pergunta | Segunda vez → explica de outro jeito; terceira → transfere. Outra pergunta que cai na mesma resposta não é repetição; "não entendi" é |
| CB-024 | Pedido amplo ("que produtos vocês têm?") | Responde com o que a base tem, até três itens; não devolve lista de opções |
| CB-025 | O que falta num bloco está em outro da base | Junta os dois; nada falta |
| CB-026, CB-027 | Pergunta sem nada na base, com ou sem outra respondida | Com outra → responde, avisa e pergunta se pode transferir; sozinha → avisa e transfere no turno |
| CB-028, CB-029 | Mais de uma coisa a perguntar | Uma pergunta por vez; a de escolha vem antes da transferência |
| CB-031 | A melhor resposta da busca não é a que o cliente citou pelo nome ("se quebrar o nível vocês trocam?") | A primeira da busca entra sempre; a citada vem junto |
| CB-032 a CB-041 | A mesma pergunta, de outro cliente, com a mesma informação na base | A fala já aprovada é reaproveitada, sem chamar o narrador (seção 7.2); mudou a pergunta, a informação ou a orientação, gera de novo |

Somam-se a eles: ato que o verificador não confirma na mensagem (descartado), mensagem que é só dado lida como irritação (caso real de 02/12/2026: descartado), escolha fora da lista (conta como tentativa), dado pelo parser sem extrator e resposta curta contra cada tipo de pergunta aberta. Mudança neste controle é medida com `rodar_casos.py` antes e depois.

