# Bloco: Máquina

Papel: decidir o turno e redigir a resposta. É o chatbot propriamente dito.
Entra: pedido do `POST /atender` (bloco Carregar), com o token de serviço no cabeçalho.
Sai: `duplicada`, `texto` (até 2 bolhas separadas por `|||`) e `acoes` (`transferencia`, `nota_interna`, `campos_personalizados`); ou erro 401, 409, 422, 429 ou 5xx com `id` rastreável.
Nós ou módulos: 1 Entrada do serviço (token, configuração, trava, mensagem repetida, estado, índice das informações) → **1b Verificador do contexto** e lista fechada do turno (F3) → 2 Caminho por regra (sem LLM) → 3 Extrator (só traduz, em trechos) → **3b Verificador do extrator** (F4) → 4 Ligar (A1 a A5 em código; o que sobra, o apontador marca na lista fechada, F4b) → 5 Investigar por assunto, com a **5b Busca nas informações** → 5c Resolver (guardas T0 a T8, tabela de transições, pergunta do catálogo gravada como expectativa) → 6 Narrador → **6b Verificador do narrador** → 7 Ações → 8 Gravar (estado, registro do turno e Langfuse).
Usa LLM: sim: extrator, narrador e, só quando sobra trecho sem ligação, o apontador. O modelo de cada papel é escolhido pelo arquiteto entre os dois do framework (seção 4.2). A busca usa dois modelos que não redigem texto: embedding e reranker (abaixo).
Parâmetros por cliente: nenhum no código; a configuração vem no pedido (campo de prompt).
Depende de: Postgres (schema próprio, papel com permissão mínima) com pgvector; provedor dos modelos; Langfuse.

Este README é o desenho. O que cada serviço já construiu, com data e prova, fica em `docs/blocks/maquina.md` do projeto.

## 5b Buscar nas informações (RAG híbrido) — decisão de 01/12/2026

**Quando roda:** dentro do Investigar, uma vez por pergunta do cliente (até 5 por turno). Turno resolvido por regra (CPF, número da opção, "sim" contra pergunta sim/não) não busca nada.

**Indexação (no passo 1):**
- O SOBRE (`### SOBRE A EMPRESA`) vira entradas (um bloco ou uma pergunta por entrada), mais o **catálogo**: bloco `##` em lista com campos separados por `|` = uma entrada por linha (formato em `docs/contratos/campo-prompt.md`).
- A cada turno, a máquina calcula o hash do SOBRE. Mudou → grava as entradas da versão nova (texto, `tsvector` em português sem acento, tokens exatos) e gera o embedding só das entradas que ainda não têm vetor. A busca por palavra e por código já funciona na hora; a por significado entra quando os vetores ficam prontos.
- Tamanho do SOBRE: ideal de 6 a 8 mil tokens; até 10 mil, bom; de 10 a 15 mil, aviso no diagnóstico; acima de 15 mil, 422 explicando o que dividir ou resumir. Nunca corta em silêncio.

**Busca (a cada pergunta):**
1. O trecho da pergunta vai **mascarado** (sem CPF nem CNPJ) ao embedding, com `input_type` de pergunta. A máscara não pode apagar código de produto.
2. Três buscas, filtradas por empresa e chatbot, sem índice aproximado (busca exata):
   - por significado: 20 entradas mais próximas (cosseno);
   - por palavra: 20 entradas (`portuguese` + `unaccent`, palavras ligadas por OU);
   - exata: entradas com o mesmo número ou código.
3. Junta as três por RRF (k = 60) e fica com as 20 melhores.
4. Reranker nas 20 → as **8 melhores** viram os candidatos.

**Escolha, em código:** o Investigar escolhe entre os 8 candidatos pela nota do reranker, pelo código ou número exato e pelo que o cliente pediu (framework, seção 8.4). Só vale resposta que estava entre os candidatos e está em dia. O limiar fica em `config/faixas.yaml`. Nenhuma clara → "não tenho essa informação".

**Modelos (variáveis do `.env`, iguais para todos, como os outros modelos):**
- `MODELO_EMBEDDING = google/gemini-embedding-001`, cortado em **1.536** dimensões e normalizado (Matryoshka);
- `MODELO_RERANK = mongodb/rerank-3-lite`.

Trocar o embedding exige reindexar todas as bases e medir de novo; trocar o reranker exige medir de novo.

**Banco (migração nova):** tabelas de entradas (por empresa, chatbot e hash do SOBRE: id, texto, `tsvector`, tokens exatos) e de vetores (`vector(1536)`, modelo). RLS filtrando pela empresa da sessão; o papel do serviço no banco continua sem DELETE: as versões antigas do SOBRE saem pela limpeza automática de 90 dias (O10).

**Medição que aprovou a escolha (01/12/2026; `scripts/medir_rag.py`, bases em `tests/rag/`):** 969 perguntas-ouro em 3 empresas fictícias; com a escolha feita pelo extrator, como era: 97,1% de acerto nas perguntas com resposta, 0,4% de erro perigoso, 100% das perguntas fora do negócio recusadas; cerca de +1,15 s por turno (média, medido do notebook) e +US$ 0,031 por mil turnos. Detalhe e tabela completa: framework, seção 10.1. A escolha passou para o código em 28/12/2026: a medição é refeita com ela antes de entrar em produção.

## Verificadores (decisão de 02/12/2026; ligação em código, 28/12/2026)

**Regra:** todo LLM tem verificador em código, sem exceção. O extrator só traduz língua para código, sem julgar nem decidir. A máquina não confia em LLM: recebe só saída verificada e confere de novo. O que sai do Carregar contexto também é verificado. Fundamentação no framework, seção 3.2 (O17).

**1b Verificador do contexto:**
- identidade (chatbot → empresa, ticket → contato);
- configuração coerente, com o aviso de assistente virtual (O1) e os termos de cada assunto (seção 4.1.1);
- estado coerente: a posição existe na tabela, a expectativa bate com ela, os valores gravados passam no catálogo e os contadores estão dentro dos limites;
- histórico do mesmo ticket e na ordem.

Estado incoerente → posição segura, com a pergunta refeita a partir do estado, e registro.

**3 Extrator só traduz (seção 8.2):** um schema só, com trechos literais da mensagem, cada um com o ato. Recebe a mensagem atual inteira e a última fala da IA; não vê o estado nem o histórico, porque o histórico contamina a leitura.

**3b Verificador do extrator (F4):** lê a mensagem por conta própria, em três camadas: normalização (acento, caixa, abreviações, letras repetidas), catálogo de atos em código, com negação, e embedding contra frases-exemplo de cada ato. Confere que cada trecho está escrito na mensagem, sem sobreposição e cobrindo o que ela diz. O leitor **veta** (decisão do responsável, 02/12/2026): o ato do extrator cai quando o catálogo não o vê e outra leitura está claramente à frente, quando há negação ou quando a mensagem é só dado; o ato que o catálogo vê e o extrator esqueceu é acrescentado. A confirmação obrigatória foi medida e reprovada (deixava de ler 42% das reclamações e 16% dos pedidos de pessoa no conjunto guardado).

**A frase passa completa** (decisão do responsável, 02/12/2026): o pedido é o que o cliente quer, inteiro, com as palavras dele (quem faz o quê, com o quê, para quem), nunca o rótulo do assunto. Ele vai ao estado, à nota do atendente e ao narrador.

**4 Ligar (seção 8.3):** quem liga cada trecho a um assunto é o código, pelo termo escrito nele. O que sobra o apontador marca na lista fechada, e a marca não conferida nunca fecha, transfere nem coleta.

**5c A máquina confere de novo:** pré-condições a cada caminho; transição fora da tabela é **barrada**, não só registrada (estado de antes, pergunta refeita, nada gravado nem executado); destino fora dos setores da configuração → setor geral.

**6b Verificador do narrador:**
- nada de bastidor nem de `{…}`; aviso de assistente virtual nas boas-vindas; até 2 bolhas;
- no máximo uma pergunta, a do catálogo;
- número, preço, horário e prazo só se estiverem na entrada, na resposta da base ou na configuração;
- o setor é o da entrada; o nome só nos turnos permitidos;
- a palavra que veio na resposta da base ou na mensagem do cliente não conta como bastidor (03/12/2026).

Se falhar: uma nova tentativa e, depois, a reserva da máquina.

**Visibilidade:** cada verificador registra `confirmado`, `descartado`, `acrescentado` e `corrigido`, com o motivo, no `diagnostico`, no log, no registro e no Langfuse, com o provedor de cada chamada.

**Medição antes de entrar:** conjunto-ouro de atos (erro perigoso ≤ 1% e reconhecimento ≥ 95% em `pede_humano`, `reclama`, `despedida` e recusa de dado); `rodar_casos.py` antes e depois; `medir_rag.py` em amostra.

## Regras

Estado por assunto, posições e tabela de transições fixas (seções 8 a 8.8) e tabela de respostas do cliente (seção 10); controle do turno da seção 5.1; o LLM traduz e redige, o código verifica e decide; nomes para o LLM, IDs para o n8n; nunca finaliza o ticket; dado pessoal mascarado em registro, log, narrador e embedding.

### Motivo antes de transferir (decisão do responsável, 02/12/2026)

"Nada transfere na hora." Reclamação, pedido de pessoa e os outros motivos de transferência passam por uma **abertura
específica** e pela compreensão do **motivo** antes do aviso de transferência. É regra genérica da máquina, para qualquer
segmento; o que é do cliente (quais assuntos existem, se "cancelamento" é um deles e que dados pede) vem do campo de
prompt.

**Toda interação tem abertura** (o responsável, 02/12/2026). Seja o primeiro contato um "oi" solto ou já um pedido
explícito, a primeira fala da IA abre o atendimento. O que muda é o **tipo de abertura**, e os tipos são definidos
pelo framework, não pelo cliente; o guia do implantador descreve cada um, para a pessoa leiga saber como o fluxo vai
se comportar:

| Tipo | Quando | O que a fala faz |
|---|---|---|
| **Padrão** | o cliente cumprimenta ou chega com um pedido comum | a `### BOAS-VINDAS` da configuração (com "assistente virtual"), e já entra no assunto se ele pediu algo |
| **Reclamação** | o cliente chega reclamando (ato `reclama`), com ou sem motivo | identifica-se ("sou a X, assistente virtual da Y") **sem** o "tudo bem, seja bem-vindo"; lamenta o que aconteceu, sem culpar; e então ou avisa o encaminhamento (com motivo) ou pergunta o que aconteceu (sem motivo) |
| **Padrão, com pedido de pessoa** | o cliente pede um atendente ("quero falar com alguém") | a abertura normal; acolhe o pedido e, **antes de encaminhar, pergunta o motivo** (o responsável, 02/12/2026: "se eu transfiro direto, perco minha função"; muitas vezes é uma dúvida que o chatbot resolve). Com o motivo: resolve a dúvida, ou transfere para o setor do assunto; sem setor, o geral. Insistiu → transfere e avisa |

Exemplo do tipo Reclamação com motivo, primeiro contato: "Olá, sou a Ana, assistente virtual da Horizonte. Sinto muito
pelo que aconteceu com o boleto. Estou encaminhando o seu atendimento ao Financeiro, que dará continuidade por aqui."
(Ilustração do comportamento; o narrador escreve com as palavras dele a partir do payload.)

- **Motivo** = o assunto + o pedido do cliente (a frase completa, item 2). Sem os dois, a máquina não sabe por que a
  pessoa reclama ou quer alguém. Dado informado sozinho (CPF, número do pedido) não é motivo.
- **Reclamação com o motivo na mensagem** ("o boleto venceu e vocês não mandaram a segunda via, que descaso"): a
  máquina transfere no mesmo turno. A fala: abertura do tipo Reclamação e, em seguida, o aviso de que a equipe do setor
  assume. O motivo vai inteiro na nota. Payload: `abertura: reclamacao` → passo `acolher_reclamacao` antes de
  `transferir`; no primeiro turno, a boas-vindas entra só como identificação.
- **Reclamação sem motivo** ("que descaso, ninguém me responde"): a máquina não transfere. Abertura do tipo Reclamação
  e a pergunta do que aconteceu, com os assuntos numerados (passos `acolher_reclamacao, perguntar_assunto`); fica a
  pergunta aberta de assunto e `transferencia_pendente`. No turno seguinte, com o motivo → transfere para o setor do
  assunto; insistiu ou continuou sem dizer → setor geral, com o que ele escreveu na nota. É o caminho que já existe
  para "pediu uma pessoa sem dizer o assunto" (framework 5.1, regras 1 e 2; tabela 8.1), estendido: dado sozinho deixa
  de contar como "sabe o que quer" quando o ato é reclamação.
- **Reclamação no meio da conversa** (depois da abertura): o passo `acolher_reclamacao` entra antes do resto da fala
  (encaminhamento ou pergunta), sem repetir a identificação.
- **Pedido de pessoa:** a mesma regra da reclamação, com a abertura padrão: sem motivo → acolhe o pedido
  (`acolher_pedido_de_atendente`) e pergunta o motivo, uma vez; com o motivo na mensagem → transfere no mesmo turno;
  insistiu → setor geral.
- **Setor geral obrigatório em toda base** (o responsável, 02/12/2026, para o guia e o treinamento da equipe): toda
  configuração tem um setor de atendimento geral, marcado `(geral)` em `### SETORES`, para onde vai a transferência sem
  setor conhecido (insistiu sem motivo, pedido fora dos assuntos). Sem a marca, vale o primeiro setor.
- **Cancelamento e os demais motivos de negócio:** não são regra do código. São assuntos que o cliente configura em
  `### ASSUNTOS`, com os dados que quiser pedir (inclusive o motivo, como dado de texto). Para um assunto desses usar a
  abertura do tipo Reclamação em vez da padrão, o implantador marca o assunto na configuração: `Cancelamento →
  Financeiro | pedir: CPF | abertura: reclamacao`. Esse assunto também transfere direto depois dos dados, sem "posso
  ajudar em algo mais?". O guia explica quando marcar.

### Solicitações da mensagem, pessoa nomeada e estado (decisão do responsável, 03/12/2026)

**Assunto sem dado a pedir (03/12/2026):** informar ou mudar para um assunto que não pede nada conclui a coleta: a IA pergunta "algo mais?" antes de passar ao setor (na primeira mensagem, junto com a boas-vindas); assunto de reclamação transfere direto. O mesmo vale quando o dado do assunto já veio na primeira mensagem.

**Por quê** (o responsável, 03/12/2026): o chatbot não tem integração com nada; ele só sabe o que está no campo de prompt, e o
núcleo de informação é o `### SOBRE A EMPRESA`. "Se a pessoa manda 2, 3, 4, 5 perguntas, a gente tem que separar essas
perguntas. A primeira eu sei, a segunda eu sei, a terceira eu não sei, a quarta eu sei. Eu respondo o que eu sei; o que
eu não sei, atendente", de forma cordial, organizada e bem estruturada.

**Solicitação** = cada pergunta ou pedido sobre a empresa que o cliente escreveu na mensagem, com as palavras dele.
Cada uma é investigada sozinha no SOBRE e recebe um **desfecho**, decidido pelo código:

| Desfecho | Quando (código) | O que a máquina faz |
|---|---|---|
| `respondida` | o Investigar escolheu uma entrada entre os candidatos **daquela pergunta** | responde com a entrada; pergunta repetida: na segunda vez explica de outro jeito, na terceira transfere (30/12/2026, framework 8.4) |
| `parcial` | a base tem só uma parte do que foi pedido (30/12/2026) | diz o que tem, nomeia o que falta e pergunta "posso transferir você?" |
| `sem_resposta` | nenhum candidato claro, ou a mesma pergunta pela terceira vez; e a solicitação não é um assunto configurado | avisa que a equipe trata; leva à transferência (regra abaixo) |
| `fora_do_negocio` | nem a base nem os assuntos chegam perto (faixas, seção 3.3) | recusa curta, cordial; não transfere por causa dela |
| `assunto` | a solicitação é um assunto de `### ASSUNTOS` e não tem entrada no SOBRE | segue o assunto (pede os dados dele, "algo mais?", transfere ao setor dele) |
| `aguardando_confirmacao` | sem resposta, e a IA perguntou "posso transferir você?" | espera o sim ou o não |
| `transferida` | foi para a equipe | entra na nota |

**Regra da transferência por solicitação:**
1. **Todas respondidas** (ou fora do negócio): responde todas, na ordem em que o cliente perguntou, em até 2 bolhas;
   a posição e a pergunta aberta não mudam.
2. **Uma solicitação só, sem resposta e sem assunto em andamento:** "não tenho essa informação", nomeando o assunto, e
   transfere no mesmo turno, com a dúvida na orientação do narrador e na nota.
3. **Uma respondida em parte, uma sem resposta com assunto em andamento (CB-009), ou mais de uma e alguma sem resposta:** responde as que sabe, avisa que as outras a equipe trata, e pergunta
   "posso transferir você?" (pergunta aberta `sim_nao`, posição `aguardando_confirmacao`). Sim → `transferida` para o
   setor do assunto em andamento, ou o setor geral; a nota lista todas as solicitações e o desfecho de cada uma. Não →
   `oferecendo_ajuda` ("posso ajudar em algo mais?"), e as sem resposta ficam registradas para a nota do fim.
4. **Pessoa ou reclamação** continuam com a regra do motivo (seção "Motivo antes de transferir", acima).

**Como cada uma é tratada:** o extrator recorta uma por trecho; a busca roda para cada pergunta, e só com os candidatos dela; o Investigar escolhe; a máquina classifica, grava o desfecho e aplica a regra acima. O narrador recebe a lista, com a pergunta, o desfecho e a resposta da base de cada uma, e continua no máximo com 2 bolhas e 1 pergunta. A reserva da máquina também leva as respostas da base.

**A máquina é o coração** (o responsável, 03/12/2026): turno, estado, o que já respondeu, o que não respondeu, o que falta,
assunto pendente, assunto respondido, transferência, campo personalizado e setor ficam na máquina, no estado. Extrator e
narrador não guardam nada.
- `Estado.solicitacoes`: `[{texto, desfecho, entrada_id, turno}]`. A `ultima_resposta` passa a sair dela (a última
  entrada respondida). O texto é o do cliente, como o `pedido`; no registro legível, no log e no Langfuse vão só os
  desfechos e os ids, mascarados como o resto.
- O verificador do contexto (1b) confere a lista como confere os outros campos: desfecho fora do catálogo, id de
  resposta que não existe na versão atual do SOBRE ou turno no futuro → descartado, com `Verificacao`.
- `diagnostico.solicitacoes`: `[{entrada, desfecho}]`, sem o texto do cliente.

**Identidade:** todo turno carrega `company_id` (a empresa: separa tudo; RLS no
banco pela empresa da sessão), `ticket_id` (a conversa) e `contato_id` (quem escreve). `conferir_identidade` roda
**antes** de ler o estado e o histórico: grava na primeira vez "o chatbot é desta empresa" e "o ticket
é deste contato" e, depois, recusa com 422 `identidade` qualquer divergência, sem ler nem gravar nada.
`verificar_estado` recomeça do zero o estado de outro chatbot ou ticket; `verificar_historico` só aceita turnos deste
ticket, em sequência. As solicitações vivem **dentro** do estado, sob (`company_id`, `ticket_id`), conferidas com o
`contato_id` como o resto: dentro da mesma empresa, uma conversa nunca vê a solicitação de outra.

**Pessoa nomeada:** seção `### USUARIOS` no campo de prompt, uma pessoa por linha: `ID Nome | Setor, Setor`
(o ID do usuário na Desk, menu Usuários; cada setor é um nome de `### SETORES`; com a pessoa em mais de um, vale o do assunto). "Quero falar com a Raquel":
- o extrator devolve o trecho com o ato `pede_humano`; o código exige o nome escrito na mensagem e um usuário da lista que
  case com ele (primeiro nome ou nome inteiro, sem acento e sem caixa);
- a máquina segue a regra do motivo (sem motivo → acolhe e pergunta o motivo uma vez); com o motivo, ou insistiu →
  `transfer` para o setor do usuário, com `acoes.transferir_para_usuario` = ID do usuário; a pessoa pedida vale mais
  que o setor do assunto;
- nome fora da lista, ou que casa com mais de um usuário → setor do assunto do motivo (sem assunto, o setor geral), com o nome na nota (decisão do responsável, 03/12, item 5);
- no n8n, o nó Transferencia repassa o corpo que a máquina montou, com o usuário quando houver.

**Casos da suíte (numeração própria do framework de chatbot, decisão do responsável de 03/12/2026):**

| Caso | Mensagem (empresa fictícia) | Esperado |
|---|---|---|
| CB-001 | "qual o horário de vocês? e vocês entregam?" (as duas no SOBRE) | `answer` com as duas respostas; nada transfere |
| CB-002 | "qual o horário? e vocês têm estacionamento?" (só o horário no SOBRE) | responde o horário, avisa sobre o estacionamento, "posso transferir você?"; sim → setor geral, as duas na nota |
| CB-003 | "qual o horário? quem ganhou o jogo?" | responde o horário e recusa a outra com cordialidade; nada transfere |
| CB-004 | "preciso da segunda via do boleto e quero cancelar" (dois assuntos configurados, nada no SOBRE) | aviso + "tudo bem?"; confirmou → pede os dados configurados do primeiro assunto, se houver, e transfere ao setor dele, sem "algo mais?"; o segundo pedido na nota |
| CB-005 | CB-002, e o cliente responde "não precisa" | `oferecendo_ajuda`; a solicitação sem resposta fica no estado e vai à nota do fim |
| CB-006 | "vocês têm estacionamento?" (só ela, sem resposta) | "não tenho essa informação" e transfere no mesmo turno, com a pergunta **no payload** e na nota |
| CB-007 | "quero falar com a Raquel" (está em `### USUARIOS`) | pergunta o motivo; com o motivo → setor da Raquel, `transferir_para_usuario` = ID dela |
| CB-008 | "quero falar com o Bruno" (não está na lista) | pergunta o motivo; depois → setor do assunto do motivo (sem assunto, o geral), "pediu para falar com Bruno" na nota |

**Diálogos de exemplo** (ilustram o comportamento; o narrador escreve com as palavras dele a partir do payload):

CB-002, empresa fictícia "Horizonte":
> Cliente: oi, qual o horário de vocês? e tem estacionamento?
> IA: Olá! Sou a Ana, assistente virtual da Horizonte. Atendemos de segunda a sexta, das 8h às 18h. ||| Sobre o
> estacionamento, eu não tenho essa informação aqui, e prefiro confirmar com a equipe para não passar nada errado a você.
> Posso transferir você para um atendente?
> Cliente: pode
> IA: Já encaminhei todas as informações ao nosso time de Atendimento. Nossa equipe dará continuidade ao seu
> atendimento por aqui. Você não precisará repetir as informações que já compartilhou conosco.
> Nota: "Solicitações: horário (respondida); estacionamento (sem resposta nas informações)."

CB-006:
> Cliente: vocês têm estacionamento?
> IA: Olá! Sou a Ana, assistente virtual da Horizonte. Sobre o estacionamento, eu não tenho essa informação aqui, então
> prefiro confirmar com a equipe para não passar nada errado a você. ||| Já passei para o nosso time de Atendimento, que
> dará continuidade ao seu atendimento por aqui.

CB-007, com `### USUARIOS` = `64010001 Raquel Souza | Suporte`:
> Cliente: quero falar com a Raquel
> IA: Olá! Sou a Ana, assistente virtual da Horizonte. Claro, posso encaminhar você para a Raquel. Antes, poderia me
> contar do que se trata, por favor?
> Cliente: a máquina parou de novo
> IA: Obrigada por explicar. Já encaminhei o seu atendimento para a Raquel, do nosso time de Suporte, que dará
> continuidade por aqui.

**Decidido pelo responsável em 03/12/2026 (CB-004).** Dois pedidos que são assuntos configurados, numa mensagem só, e nada
sobre eles no SOBRE. O exemplo do responsável de 03/12 é: "Não tenho essa informação aqui. Para te auxiliar melhor, vou te
transferir para um atendente. Tudo bem?" → "tudo" → transfere para o setor responsável. Só que, se o assunto pede dados
(`pedir: CPF`, por exemplo), a IA pede o dado antes de transferir. A regra:
- aviso + "Tudo bem?" → sim → a IA pede os dados configurados do primeiro assunto (porque o
  implantador pediu) e transfere ao setor dele, sem "algo mais?"; o segundo pedido vai à nota. Sem dados configurados,
  transfere logo depois do sim, exatamente como no exemplo do responsável.

### Campos de ticket pela conversa e campo marcado pelo assunto (03/12/2026)

- **`ID | classificar`** em `### CAMPOS` (campo de opção, contexto ticket): o campo **não se pergunta**. O código compara
  cada trecho da mensagem com as opções do campo, pelo reranker, nas três faixas (framework, seção 3.3). Na faixa
  ambígua, o campo fica vazio.
- **Máquina:** `Estado.campos[field_id] = option_id`; o primeiro preenchimento vale, o seguinte só entra com o campo
  vazio; nada é perguntado e a posição não muda. Vai com a transferência ou o encerramento (`_acoes_campos`) e na nota.
- **`| marcar: <campo> = <opção>`** em `### ASSUNTOS`: ao identificar o assunto, a máquina grava a opção, sem LLM.
- **Contexto do campo** (contato ou ticket, lido do banco do helpdesk): campo de contato grava sem `ticketId`.
- **Diagnóstico:** `classificacoes` (`campo`, `opcao`, `gravado`) do turno.

### Assunto em andamento e a necessidade do cliente (orientação do responsável, 03/12/2026; CB-009)

- **A necessidade contada pelo cliente é solicitação** ("meu maior desafio é perder conversa no WhatsApp"): a busca
  acha a resposta da base que trata dela; a máquina responde (`responder_duvida`) e, com o assunto identificado,
  pergunta o "algo mais?" antes de passar ao setor. O narrador mostra que entendeu e redige com a base, sem frase pronta.
- **Pergunta sem resposta com assunto em andamento** (assunto de turnos anteriores): conta como a segunda solicitação
  da conversa → aviso + "posso transferir você?" (`solicitacoes_parciais`, `aguardando_confirmacao`); sim → transfere
  com tudo na nota; não → "algo mais?". Sem assunto em andamento, a pergunta solta sem resposta transfere no mesmo
  turno (exemplo 1 de 03/12).
- **Terceira vez da mesma pergunta** transfere, mesmo com assunto em andamento: duas explicações não resolveram.
- Código em `app/investigar.py` (`conduzir`), caso em `tests/casos/investigar/CB-009.json`.

## Erros previstos

- JSON inválido do extrator → 1 reparo, depois `clarify`. Recusa, corte ou erro do provedor → leitura falhada.
- Narrador falha ou mostra bastidor → uma nova tentativa, depois a resposta montada pela máquina.
- Configuração inválida → 422 com a seção; SOBRE acima de 15 mil tokens → 422.
- **Busca, sempre marcada no `diagnostico` (`busca`: `completa`, `sem_embedding`, `sem_rerank`, `lista_inteira`):**
  - embedding fora do ar ou acima de 2 s → busca só por palavra e código;
  - reranker fora do ar ou acima de 2 s → os 8 primeiros do RRF;
  - banco da busca fora do ar → a lista inteira de entradas (cabe pelo limite de tamanho);
  - em nenhum caso o cliente fica sem resposta, e a regra "id só entre os candidatos mostrados" vale sempre.

## Testes

- Casos TUR-001 a TUR-010 e CB-001 a CB-041 (framework, seção 5.1); `pytest` (suíte inteira, inclusive via HTTP), com embedding e reranker falsos.
- Busca: testes do formato do catálogo e dos tokens exatos; busca no Postgres com pgvector (pulados sem `TESTE_DATABASE_URL`); cada reserva da busca provocada.
- `scripts/rodar_casos.py` com os modelos reais (movimento e JSON 100%, antes e depois).
- `scripts/medir_rag.py` com as bases de `tests/rag/` sempre que mudar embedding, reranker, formato do SOBRE ou limiar da escolha.
- Replay pelo registro (o registro guarda os candidatos, com as notas) e replay em lote antes de mudança em produção (anexo 4.4.1 D).

## Obrigatórios (framework, seção 3.1)

O1 aviso de assistente virtual · O2 pessoa a qualquer momento · O3 só informações do negócio · O4 regra da conexão (janela de 24 h só na API oficial) · O5 modelo reserva por papel · O6 orçamento de tempo (embedding e reranker entram nele) · O7 modelos fixados por versão · O8 resistente a manipulação · O9 limite de consumo · O10 retenção e exclusão (inclui as versões antigas do SOBRE) · O11 estado expira pela regra do cliente · O12 turno como par · O15 métricas por turno · O16 posição só por transição aceita e resposta só pela tabela de respostas, entre os candidatos da busca · O17 verificador em toda LLM · O18 Langfuse Cloud em todo turno. Nenhum se desliga por configuração.
