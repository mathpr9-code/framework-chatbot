# Bloco: Máquina

Papel: decidir o turno e redigir a resposta. É o chatbot propriamente dito.
Entra: pedido do `POST /atender` (bloco Carregar), com o token de serviço no cabeçalho.
Sai: `duplicada`, `texto` (até 2 bolhas separadas por `|||`) e `acoes` (`campos_personalizados`, `nota_interna`, `transferir_para` e, desenho de 03/12/2026, `transferir_para_usuario`); ou erro 401, 409, 422 ou 5xx com `id` rastreável.
Nós ou módulos (serviço da máquina, `docs/maquina.md`; fluxo v1.7, que acrescenta as solicitações da mensagem e `### USUARIOS`): 1 Entrada do serviço (token, configuração, trava, mensagem repetida, estado, índice das informações) → **1b Verificador do contexto** → 2 Caminho por regra (sem LLM) → 2b Buscar nas informações (RAG) → 3 Extrator (só traduz, schema por posição) → **3b Verificador do extrator** → 4 Máquina confere de novo (só leitura verificada, pré-condições, transição que barra) → 5 Investigar e Resolver (máquina de estados, regras em ordem fixa) → 6 Narrador → **6b Verificador do narrador** → 7 Ações → 8 Gravar (estado e registro do turno).
Usa LLM: sim, dois papéis: extrator (`app/prompts/extrator.md`, schema estrito gerado da configuração) e narrador (`app/prompts/narrador.md`). O modelo de cada papel vem do catálogo e é escolhido por cliente (framework, seção 4.2); ponto de partida medido: extrator `anthropic/claude-haiku-5.5` (raciocínio desligado), narrador `anthropic/claude-haiku-5.5` (raciocínio `low`). Parâmetros por família em `llm._parametros_do_modelo`. A busca usa dois modelos que não redigem texto: embedding e reranker (abaixo).
Parâmetros por cliente: nenhum no código; a configuração vem no pedido (campo de prompt).
Depende de: Postgres (schema próprio, papel com permissão mínima) com pgvector; OpenRouter (LLM, embedding e rerank); Langfuse.

✅ Feito em 02/12/2026: entrada sem variável sem resolver; fala sem bastidor, com o aviso de assistente virtual nas
boas-vindas, com no máximo uma pergunta, sem número que não veio da entrada, da conversa ou da parte da empresa no
system e, na transferência, sem outro setor no lugar do destino. Recusa → nova tentativa → reserva da máquina;
`narrador:descartado:fala` no diagnóstico. Conferido nas 94 falas reais da rodada de 02/12: nenhuma seria recusada.

## 2b Buscar nas informações (RAG híbrido) — decisão de 01/12/2026

**Quando roda:** só quando o caminho por regra não resolveu o turno (o turno vai ao extrator). Turno resolvido por regra (CPF, número da opção, "sim" contra pergunta sim/não) não busca nada.

**Indexação (no passo 1):**
- O SOBRE (`### SOBRE A EMPRESA`) vira entradas como hoje (`app/respostas.py`), mais o **catálogo**: bloco `##` em lista com campos separados por `|` = uma entrada por linha (formato em `docs/contratos/campo-prompt.md`).
- A cada turno, a máquina calcula o hash do SOBRE. Mudou → grava as entradas da versão nova (texto, `tsvector` em português sem acento, tokens exatos) e gera o embedding só das entradas que ainda não têm vetor. A busca por palavra e por código já funciona na hora; a por significado entra quando os vetores ficam prontos.
- Tamanho do SOBRE: ideal de 6 a 8 mil tokens; até 10 mil, bom; de 10 a 15 mil, aviso no diagnóstico; acima de 15 mil, 422 explicando o que dividir ou resumir. Nunca corta em silêncio.

**Busca (a cada turno que vai ao extrator):**
1. A mensagem do cliente vai **mascarada** (sem CPF, telefone etc.) ao embedding, com `input_type` de pergunta. A máscara não pode apagar código de produto.
2. Três buscas, filtradas por empresa e chatbot, sem índice aproximado (busca exata):
   - por significado: 20 entradas mais próximas (cosseno);
   - por palavra: 20 entradas (`portuguese` + `unaccent`, palavras ligadas por OU);
   - exata: entradas com o mesmo número ou código.
3. Junta as três por RRF (k = 60) e fica com as 20 melhores.
4. Reranker nas 20 → as **8 melhores** viram os candidatos.

**Extrator:** recebe os 8 candidatos (id, título, texto) **na mensagem do usuário**, junto do estado e da conversa, para as instruções fixas continuarem em cache. Aponta um id, `nenhuma` ou `fora_do_negocio`. O roteamento (`## Quem atende o quê`) e os assuntos continuam sempre no prompt, sem depender da busca.

**Decisão em código:** id fora dos candidatos → vale `nenhuma` ("não tenho essa informação" e transfere, com a dúvida na nota). Sem limiar de nota do reranker: a medição mostrou que o extrator restrito aos candidatos já fica dentro da meta.

**Modelos (variáveis do `.env`, iguais para todos, como os outros modelos):**
- `MODELO_EMBEDDING = google/gemini-embedding-001`, cortado em **1.536** dimensões e normalizado (Matryoshka);
- `MODELO_RERANK = mongodb/rerank-3-lite`.

Trocar o embedding exige reindexar todas as bases e medir de novo; trocar o reranker exige medir de novo.

**Banco (migração nova):** tabelas de entradas (por empresa, chatbot e hash do SOBRE: id, texto, `tsvector`, tokens exatos) e de vetores (`vector(1536)`, modelo). RLS filtrando pela empresa da sessão; o papel `mp_chatbot_app` continua sem DELETE: as versões antigas do SOBRE saem pela limpeza automática de 90 dias (O10).

**Medição que aprovou a escolha (01/12/2026; `scripts/medir_rag.py`, bases em `tests/rag/`):** 969 perguntas-ouro em 3 empresas fictícias; com o extrator: 97,1% de acerto nas perguntas com resposta, 0,4% de erro perigoso, 100% das perguntas fora do negócio recusadas; cerca de +1,15 s por turno (média, medido do notebook) e +US$ 0,031 por mil turnos. Detalhe e tabela completa: framework, seção 10.1.

## Verificadores (decisão de 02/12/2026; em construção)

**Regra:** todo LLM tem verificador em código, sem exceção. O extrator só traduz língua para código, sem julgar nem decidir. A máquina não confia em LLM: recebe só saída verificada e confere de novo. O que sai do Carregar contexto também é verificado. Fundamentação no framework, seção 3.2 (O17); fontes e limites em `docs/pesquisas/verificadores.md` e `docs/pesquisas/2026-12-02-verificacao-de-llm.md`.

**1b Verificador do contexto** (`app/verificadores/contexto.py`):
- identidade (chatbot → empresa, ticket → contato);
- configuração coerente, com o aviso de assistente virtual (O1);
- estado coerente:
  - a posição existe na tabela;
  - a pergunta aberta bate com a posição;
  - o dado pendente existe;
  - os valores gravados passam no catálogo;
  - os contadores estão dentro dos limites;
- histórico do mesmo ticket e na ordem;
- candidatos da busca existentes na versão atual das informações.

Estado incoerente → posição segura, com a pergunta refeita a partir do estado, e registro.

✅ Feito em 02/12/2026: `app/verificadores/contexto.py` (`verificar_config`, `verificar_estado`, `verificar_historico`, `verificar_candidatos`), ligado em `app/servico.py`; `diagnostico.verificacoes`, log, registro e Langfuse. Achado na construção: depois do encerramento, o turno novo ainda recebia a conversa do atendimento anterior; o verificador do histórico corta. Testes: `tests/test_verificador_contexto.py` (todo estado produzido pelos casos da suíte passa sem correção) e quatro cenários em `tests/test_servico.py`.

✅ Leitor independente, camadas 1 e 2 (02/12/2026): `app/leitura.py` (normalização) e `app/atos.py` (catálogo de atos com negação e pergunta aberta), medidos em `scripts/medir_atos.py` no conjunto-ouro (`tests/atos/`). No conjunto guardado: nenhum ato perigoso a mais (0/280) e reconhecimento de 51% a 89% nos atos com meta. O catálogo acrescenta e veta; descartar o que o extrator traduziu depende do embedding (camada 3).

✅ Camada 3, embedding (02/12/2026, rodada de US$ 0,0032): como confirmador não passou (reconhecimento de 58% a 91% nos atos perigosos; assunto errado confirmado 2,6%); como veto, no guardado, com margem 0,03 nos atos e 0,06 no assunto: pedido de pessoa recusa 2% dos certos e pega 96% dos errados, despedida 2% e 92%, reclamação 16% e 88% (com 0,06: 7% e 75%), assunto 3% e 85%. **Decisão do responsável (02/12): o verificador veta.** A prova com o extrator real é do passo 4.

**3 Extrator só traduz:**
- schema pequeno por posição (coletando dado, escolhendo opção, abertura ou assunto, "algo mais?");
- atos em lista fechada: `pergunta`, `pede_pessoa`, `reclama`, `despede`, `recusa_dado`, `nao_sabe`;
- saem `sentimento`, `tem_pedido` (o código calcula) e `quer_encerrar` (a máquina decide pelo ato `despede` e pela posição);
- recebe só a mensagem atual inteira, a última fala da IA e a pergunta aberta. O histórico longo contamina a leitura (AMEL, Laban), e o que já foi dito vive no estado.

**3b Verificador do extrator** (`app/verificadores/extrator.py`): lê a mensagem inteira, independente do extrator, em três camadas:
1. normalização (acento, caixa, abreviações de WhatsApp, letras repetidas; "!!!" e CAIXA ALTA como sinais);
2. catálogo de atos em código, com negação e com o contexto da pergunta aberta;
3. embedding contra frases-exemplo de cada ato e contra a descrição de cada assunto (mesmo modelo da busca; limiar medido).

O que ele confirma em cada campo:
- **valor de dado:** escrito na mensagem e válido no catálogo;
- **opção:** o código casa com a lista; nada casa → "fora da lista", e a tentativa conta;
- **assunto:** está na configuração. O extrator traduz o que o cliente quer no assunto da empresa ("quero revender os produtos de vocês" = Orçamento), sem confirmação e sem veto por embedding (decisão do responsável, 02/12/2026: na prova do passo 4 o veto tirou assuntos certos e não pegou nenhum erro);
- **pedido e pergunta:** as palavras estão na mensagem. **A frase passa completa** (decisão do responsável, 02/12/2026): o pedido é o que o cliente quer, inteiro, com as palavras dele (quem faz o quê, com o quê, para quem), nunca o rótulo do assunto; com assunto novo e sem pedido traduzido, o pedido é a própria mensagem. Ele vai ao estado, à nota do atendente e ao narrador (`pedido_do_cliente`), em qualquer segmento;
- **entrada:** está entre os candidatos;
- **atos:** o leitor **veta** (decisão do responsável, 02/12/2026): o ato do extrator é descartado quando o catálogo não o vê e outra leitura (o "nenhum" ou outro ato) está claramente à frente no embedding, ou quando há negação ou a mensagem é só dado; o ato que o catálogo vê e o extrator esqueceu é acrescentado. A confirmação obrigatória foi medida e reprovada (deixava de ler 42% das reclamações e 16% dos pedidos de pessoa no conjunto guardado).

Regras entre campos:
- **cobertura:** mensagem que é só dado não carrega ato;
- **coerência:** atos incompatíveis são descartados;
- **sem embedding:** valem as camadas 1 e 2, e o resto fica marcado `sem_embedding`.

Saída: `LeituraVerificada`, o único tipo que a máquina aceita.

✅ Código do passo 4 (02/12/2026, aguarda a prova com o modelo real): `app/prompts/extrator.md` reescrito (tradutor, atos com trecho, 6 exemplos de empresas fictícias) e `extrator_turno.md` (respostas, última fala, pergunta aberta e mensagem; sem histórico e sem estado); `turno.schema_extrator` com os atos da posição (`recusa_dado` e `nao_sabe` só com pergunta de dado ou de opções) e nenhuma união; `app/verificadores/extrator.py`; `app/atos.LeitorVetorial` (embedding da mensagem, 2 s, referências em cache); `maquina.decidir(LeituraVerificada)`; `regras` devolvem `LeituraVerificada`. Casos `28_so_dado_nao_e_irritacao` (o 19) e `29_escolha_fora_da_lista_conta_tentativa` (o 02), com a saída real da rodada de 02/12: os dois falham sem o verificador e passam com ele. Registro antigo (com `sentimento`, `pediu_humano`, `quer_encerrar`) é lido e convertido para o replay. Medição honesta: `scripts/medir_leitura.py` (extrator real + verificador nos conjuntos-ouro de atos e assuntos).

**4 A máquina confere de novo:**
- pré-condições a cada caminho (o dado passa no catálogo de novo, o setor existe);
- transição fora da tabela é **barrada**, não só registrada;
- quebrou → a decisão segura da tabela, registrada.

✅ Feito em 02/12/2026: `maquina.fechar` confere toda decisão antes de entregar. Transição fora da tabela →
`_barrar` (estado de antes, `clarify` pedindo de novo o que estava aberto, nada gravado nem executado,
`maquina:barrado:transicao`); destino da transferência fora dos setores da configuração → setor geral
(`maquina:corrigido:destino`). As verificações da máquina vão ao `diagnostico.verificacoes`, ao log e ao Langfuse.
**Achado ao ligar a barreira:** o primeiro contato só com um dado (sem assunto) dava as boas-vindas sem perguntar o
assunto, e a transição ficava fora da tabela (antes só era anotado). Corrigido pela regra que já existia: a boas-vindas
pergunta o assunto. Testes: `tests/test_maquina_confere.py` e o do campo de texto em `test_turno.py`.

**6b Verificador do narrador** (`app/verificadores/narrador.py`):
- o que já existe: bastidor, aviso de assistente virtual, bolhas;
- nenhuma `{…}`;
- no máximo uma pergunta, e a pergunta pedida pelos passos;
- número, preço, horário e prazo só se estiverem na entrada, na resposta da base ou na configuração;
- o setor é o da entrada;
- o nome só nos turnos permitidos;
- tom grave recusado.

Se falhar: uma nova tentativa e, depois, a reserva da máquina.

**Visibilidade:** cada verificador registra `confirmado`, `descartado`, `acrescentado` e `corrigido`, com o motivo, no `diagnostico`, no log, no registro e no Langfuse. O provedor da OpenRouter de cada chamada também é registrado.

**Medição antes de entrar:**
- conjunto-ouro de atos (`tests/atos/ouro.jsonl`): erro perigoso ≤ 1% e reconhecimento ≥ 95% em `pede_pessoa`, `reclama`, `despede` e `recusa_dado`;
- `rodar_casos.py` antes e depois;
- `medir_rag.py` em amostra.

## Regras

Máquina de estados das seções 8, 8.1 e 8.2 (posições, tabela de transições fixa, schema por posição, regras sem LLM) e tabela de respostas do cliente (seção 10); controle do turno da seção 5.1 (pergunta aberta, caminho por regra, busca, extrator que só traduz, verificadores, transições permitidas, resposta só de candidato, narrador só com a entrada escolhida); o LLM traduz e redige, o código verifica e decide; nenhum LLM sem verificador; nomes para o LLM, IDs para o n8n; nunca finaliza o ticket; dado pessoal mascarado em registro, log, narrador e embedding.

### Motivo antes de transferir (decisão do responsável, 02/12/2026; desenho, aguarda aprovação antes do código)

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
✅ **Feito em 02/12/2026:** `maquina._sabe_o_motivo` (assunto ou pedido) decide a pergunta antes de transferir, para
reclamação e pedido de pessoa; `PayloadNarrador.abertura` (`padrao` | `reclamacao`, `modelos.ABERTURAS`), escolhida
pela máquina (`_abertura`, pelo motivo do turno ou pela marca do assunto); `_entrada` com o campo `abertura` e o passo
`acolher_reclamacao`; `narrador.md` descreve os tipos como comportamento; parser aceita `| abertura: reclamacao`
(`AssuntoConfig.abertura`); assunto marcado transfere direto depois dos dados. A tabela de transições não mudou.
Casos 32 (reclamação com motivo no primeiro contato) e 33 (reclamação depois de só um dado); caso 10 ajustado (pergunta
o motivo antes); `tests/test_abertura.py`. Tudo isso entra no guia do implantador (F24): os tipos de abertura, quando
cada um acontece, a marca do assunto, o setor geral obrigatório e como o fluxo faz o parse.

### Solicitações da mensagem, pessoa nomeada e estado (decisão do responsável, 03/12/2026; fluxo v1.7)

✅ **Solicitações feitas no serviço (03/12/2026, item 3 do plano, commits `cfdaa82` a `183d01d`):** busca por pergunta com teto de 5, extrator com `duvidas`, verificador por solicitação, máquina com `Estado.solicitacoes`, confirmação "posso te transferir?" lida pelo código, nota com todas as solicitações, orientação ao narrador em lista, reserva com as respostas, verificador do narrador sem falso bastidor; casos CB-001 a CB-006 (`tests/casos/34` a `39`) e `tests/test_solicitacoes.py`; `pytest` 908. ✅ **`### USUARIOS` feito no serviço (03/12/2026, item 4):** parser `ID Nome | Setor, Setor` (uma pessoa pode estar em mais de um setor, decisão do responsável); o extrator devolve `pessoa` só quando a empresa cadastrou a equipe; o verificador exige o pedido de falar com ela e o nome escrito na mensagem, e casa com a lista pelo primeiro nome ou pelo nome inteiro; a máquina pergunta o motivo, sempre, e transfere para o setor dela (com ela em mais de um setor, o do assunto) com `transferir_para_usuario`; nome fora da lista ou ambíguo → setor do assunto do motivo (sem assunto, o geral), com o nome na nota (decisão de 03/12, item 5); o narrador recebe `pessoa`. Casos CB-007 e CB-008 (`tests/casos/40` e `41`, configuração `_config_usuarios.txt`). **Falta no n8n:** o nó Transferencia passar o `userId`.

✅ **Assunto sem dado a pedir (03/12/2026, item 5; erro achado na conta de teste):** informar ou mudar para um assunto que não pede nada conclui a coleta: a IA pergunta "algo mais?" antes de passar ao setor (na primeira mensagem, junto com a boas-vindas); assunto de reclamação transfere direto. Linhas `informou_assunto` e `mudou_assunto` da 8.1 com `oferecendo_ajuda`. O mesmo vale quando o dado do assunto já veio na primeira mensagem. Casos `tests/casos/42` a `47` (`_config_sem_dado.txt`).

**Por quê** (o responsável, 03/12/2026): o chatbot não tem integração com nada; ele só sabe o que está no campo de prompt, e o
núcleo de informação é o `### SOBRE A EMPRESA`. "Se a pessoa manda 2, 3, 4, 5 perguntas, a gente tem que separar essas
perguntas. A primeira eu sei, a segunda eu sei, a terceira eu não sei, a quarta eu sei. Eu respondo o que eu sei; o que
eu não sei, atendente", de forma cordial, organizada e bem estruturada. Até aqui o turno inteiro tratava **uma** dúvida
por mensagem: a segunda e a terceira sumiam sem registro, e uma dúvida sem resposta fazia a máquina transferir sem
responder as que ela sabia.

**Solicitação** = cada pergunta ou pedido sobre a empresa que o cliente escreveu na mensagem, com as palavras dele.
Cada uma é investigada sozinha no SOBRE e recebe um **desfecho**, decidido pelo código:

| Desfecho | Quando (código) | O que a máquina faz |
|---|---|---|
| `respondida` | o extrator apontou uma entrada entre os candidatos **daquela pergunta** e o verificador confirmou | responde com a entrada; pergunta repetida: na segunda vez explica de outro jeito, na terceira transfere (30/12/2026, framework 8.4) |
| `parcial` | a base tem só uma parte do que foi pedido (30/12/2026) | diz o que tem, nomeia o que falta e pergunta "posso te transferir?" |
| `sem_resposta` | "nenhuma", id fora dos candidatos, ou a mesma pergunta pela terceira vez; e a solicitação não é um assunto configurado | avisa que a equipe trata; leva à transferência (regra abaixo) |
| `fora_do_negocio` | `fora_do_negocio` | recusa curta, cordial; não transfere por causa dela |
| `assunto` | a solicitação é um assunto de `### ASSUNTOS` e não tem entrada no SOBRE | segue o assunto como hoje (pede os dados dele, "algo mais?", transfere ao setor dele) |
| `aguardando_confirmacao` | sem resposta, e a IA perguntou "posso te transferir?" | espera o sim ou o não |
| `transferida` | foi para a equipe | entra na nota |

**Regra da transferência por solicitação** (seção 3 do plano de 03/12/2026, no CLAUDE.md):
1. **Todas respondidas** (ou fora do negócio): responde todas, na ordem em que o cliente perguntou, em até 2 bolhas;
   a posição e a pergunta aberta continuam como hoje.
2. **Uma solicitação só, sem resposta:** "não tenho essa informação", nomeando o assunto, e transfere no mesmo turno
   (como hoje), com a dúvida **no payload do narrador** (hoje ela só vai à nota: bug do `_transferir`) e na nota.
3. **Uma respondida em parte, ou mais de uma e alguma sem resposta:** responde as que sabe, avisa que as outras a equipe trata, e pergunta
   "posso te transferir?" (pergunta aberta `sim_nao`, posição `aguardando_confirmacao`). Sim → `transferida` para o
   setor do assunto em andamento, ou o setor geral; a nota lista todas as solicitações e o desfecho de cada uma. Não →
   `oferecendo_ajuda` ("posso ajudar em algo mais?"), e as sem resposta ficam registradas para a nota do fim.
4. **Pessoa ou reclamação** continuam com a regra do motivo (seção "Motivo antes de transferir", acima).

**Pontos de código (peças da tabela do Rumo):**
- **Separar as perguntas (2b):** `app/leitura.py` já divide as orações com "?"; a busca roda uma vez por oração
  interrogativa e une os candidatos (até 8 por pergunta, sem repetir). Mensagem sem "?" → uma busca, como hoje. Custo:
  um embedding e um rerank por pergunta (centavos por mil turnos), dentro do limite de tempo (O6).
- **Extrator (3):** `duvidas: [{duvida, entrada, assunto}]`, uma por pergunta ou pedido, com as palavras do cliente;
  `entrada` = id entre os candidatos, `nenhuma` ou `fora_do_negocio`; `assunto` = o nome do assunto configurado a que
  aquela solicitação corresponde, ou vazio. Lista de objetos de texto, sem união de tipos (limite do schema do Haiku).
  Os campos de cima (`assunto`, `pedido`) continuam: o assunto em andamento é um por mensagem (o primeiro), e o pedido
  é a frase inteira. `pessoa` (o nome que o cliente citou, com o trecho) entra para os usuários (abaixo). Registro
  antigo (`duvida` e `entrada` soltos) é lido como uma lista de um item. Skill `mp-haiku-5-5`; 2 exemplos novos de
  segmentos diferentes, com empresas fictícias.
- **Verificador do extrator (3b):** confere cada item como hoje confere a dúvida (palavra da mensagem; entrada só entre
  os candidatos da pergunta dela; assunto na configuração); item descartado vira `Verificacao`. O ato `pergunta` passa
  a valer por oração, sem descartar a segunda.
- **Máquina (5):** classifica cada item, aplica a regra acima e grava em `Estado.solicitacoes`. Linhas novas na 8.1:
  qualquer posição viva + `solicitacoes_parciais` → `aguardando_confirmacao`; `aguardando_confirmacao` (sobre a
  transferência) + confirmou → `transferida`; + negou → `oferecendo_ajuda`. A linha antiga de `aguardando_confirmacao`
  (confirmação de dados, passo 0.5) fica como está.
- **Payload e narrador (6):** `PayloadNarrador.solicitacoes`, uma por item, com a pergunta, o desfecho e, se
  respondida, a resposta da base; passo novo `pedir_confirmacao_transferencia`. `narrador.md` explica os campos em lista
  e ganha 1 exemplo. Continua no máximo 2 bolhas e 1 pergunta (a da confirmação, quando houver). A reserva da máquina
  passa a levar as respostas da base.
- **Verificador do narrador (6b):** a palavra que veio na resposta da base ou na mensagem do cliente deixa de contar
  como bastidor (aprovado em 03/12/2026: a funcionalidade "Tarefas" de um SOBRE era recusada). Números: todas as
  respostas vão na entrada, então a conferência de número continua igual.

**A máquina é o coração** (o responsável, 03/12/2026): turno, estado, o que já respondeu, o que não respondeu, o que falta,
assunto pendente, assunto respondido, transferência, campo personalizado e setor ficam na máquina, no estado. Extrator e
narrador não guardam nada.
- `Estado.solicitacoes`: `[{texto, desfecho, entrada_id, turno}]`. A `ultima_resposta` passa a sair dela (a última
  entrada respondida). O texto é o do cliente, como o `pedido`; no registro legível, no log e no Langfuse vão só os
  desfechos e os ids, mascarados como o resto.
- O verificador do contexto (1b) confere a lista como confere os outros campos: desfecho fora do catálogo, id de
  resposta que não existe na versão atual do SOBRE ou turno no futuro → descartado, com `Verificacao`.
- `diagnostico.solicitacoes`: `[{entrada, desfecho}]`, sem o texto do cliente.

**Identidade, relida em 03/12/2026 (plano, 4E):** todo turno carrega `company_id` (a empresa: separa tudo; RLS no
banco pela empresa da sessão), `ticket_id` (a conversa) e `contato_id` (quem escreve). `conferir_identidade` roda
**antes** de ler o estado e o histórico (`app/servico.py`): grava na primeira vez "o chatbot é desta empresa" e "o ticket
é deste contato" e, depois, recusa com 422 `identidade` qualquer divergência, sem ler nem gravar nada.
`verificar_estado` recomeça do zero o estado de outro chatbot ou ticket; `verificar_historico` só aceita turnos deste
ticket, em sequência. As solicitações vivem **dentro** do estado, sob (`company_id`, `ticket_id`), conferidas com o
`contato_id` como o resto: dentro da mesma empresa, uma conversa nunca vê a solicitação de outra. Sem lacuna.

**Pessoa nomeada (4B):** seção nova `### USUARIOS` no campo de prompt, uma pessoa por linha: `ID Nome | Setor`
(o ID do usuário na Desk, menu Usuários; o setor é um nome de `### SETORES`). "Quero falar com a Raquel":
- o extrator devolve `pessoa` com o trecho; o verificador exige o nome escrito na mensagem e um usuário da lista que
  case com ele (primeiro nome ou nome inteiro, sem acento e sem caixa);
- a máquina segue a regra do motivo (sem motivo → acolhe e pergunta o motivo uma vez); com o motivo, ou insistiu →
  `transfer` para o setor do usuário, com `acoes.transferir_para_usuario` = ID do usuário; a pessoa pedida vale mais
  que o setor do assunto;
- nome fora da lista, ou que casa com mais de um usuário → setor do assunto do motivo (sem assunto, o setor geral), com o nome na nota (decisão do responsável, 03/12, item 5);
- no n8n, o nó Transferencia passa o `userId` quando vier. **A confirmar quando o n8n voltar:** o corpo do
  `PUT ticket/update` com usuário, copiado de um fluxo que já está em uso.

**Casos da suíte (numeração própria do framework de chatbot, decisão do responsável de 03/12/2026):**

| Caso | Mensagem (empresa fictícia) | Esperado |
|---|---|---|
| CB-001 | "qual o horário de vocês? e vocês entregam?" (as duas no SOBRE) | `answer` com as duas respostas; nada transfere |
| CB-002 | "qual o horário? e vocês têm estacionamento?" (só o horário no SOBRE) | responde o horário, avisa sobre o estacionamento, "posso te transferir?"; sim → setor geral, as duas na nota |
| CB-003 | "qual o horário? quem ganhou o jogo?" | responde o horário e recusa a outra com cordialidade; nada transfere |
| CB-004 | "preciso da segunda via do boleto e quero cancelar" (dois assuntos configurados, nada no SOBRE) | aviso + "tudo bem?"; confirmou → pede os dados configurados do primeiro assunto, se houver, e transfere ao setor dele, sem "algo mais?"; o segundo pedido na nota |
| CB-005 | CB-002, e o cliente responde "não precisa" | `oferecendo_ajuda`; a solicitação sem resposta fica no estado e vai à nota do fim |
| CB-006 | "vocês têm estacionamento?" (só ela, sem resposta) | "não tenho essa informação" e transfere no mesmo turno, com a pergunta **no payload** e na nota |
| CB-007 | "quero falar com a Raquel" (está em `### USUARIOS`) | pergunta o motivo; com o motivo → setor da Raquel, `transferir_para_usuario` = ID dela |
| CB-008 | "quero falar com o Bruno" (não está na lista) | pergunta o motivo; depois → setor geral, "pediu para falar com Bruno" na nota |

**Diálogos de exemplo** (ilustram o comportamento; o narrador escreve com as palavras dele a partir do payload):

CB-002, empresa fictícia "Horizonte":
> Cliente: oi, qual o horário de vocês? e tem estacionamento?
> IA: Olá! Sou a Ana, assistente virtual da Horizonte. Atendemos de segunda a sexta, das 8h às 18h. ||| Sobre o
> estacionamento, eu não tenho essa informação aqui, e prefiro confirmar com a equipe para não te passar nada errado.
> Posso te transferir para um atendente?
> Cliente: pode
> IA: Já encaminhei todas as informações ao nosso time de Atendimento. Nossa equipe dará continuidade ao seu
> atendimento por aqui. Você não precisará repetir as informações que já compartilhou conosco.
> Nota: "Solicitações: horário (respondida); estacionamento (sem resposta nas informações)."

CB-006:
> Cliente: vocês têm estacionamento?
> IA: Olá! Sou a Ana, assistente virtual da Horizonte. Sobre o estacionamento, eu não tenho essa informação aqui, então
> prefiro confirmar com a equipe para não te passar nada errado. ||| Já passei para o nosso time de Atendimento, que
> vai te auxiliar melhor por aqui.

CB-007, com `### USUARIOS` = `64010001 Raquel Souza | Suporte`:
> Cliente: quero falar com a Raquel
> IA: Olá! Sou a Ana, assistente virtual da Horizonte. Claro, posso te encaminhar para a Raquel. Antes, poderia me
> contar do que se trata, por favor?
> Cliente: a máquina parou de novo
> IA: Obrigada por explicar. Já encaminhei o seu atendimento para a Raquel, do nosso time de Suporte, que dará
> continuidade por aqui.

**Decidido pelo responsável em 03/12/2026: opção (a) (CB-004).** dois pedidos que são assuntos configurados, numa mensagem só, e nada
sobre eles no SOBRE. O exemplo do responsável de 03/12 é: "Não tenho essa informação aqui. Para te auxiliar melhor, vou te
transferir para um atendente. Tudo bem?" → "tudo" → transfere para o setor responsável. Só que, se o assunto pede dados
(`pedir: CPF`, por exemplo), hoje a IA pede o dado antes de transferir. Duas leituras:
- **(a), a decidida:** aviso + "Tudo bem?" → sim → a IA pede os dados configurados do primeiro assunto (porque o
  implantador pediu) e transfere ao setor dele, sem "algo mais?"; o segundo pedido vai à nota. Sem dados configurados,
  transfere logo depois do sim, exatamente como no exemplo do responsável.
- **(b):** aviso + "Tudo bem?" → sim → transfere na hora, sem pedir dado nenhum, mesmo que o assunto peça.

### Campos de ticket pela conversa e campo marcado pelo assunto (plano de go-live, 3B e 3C; 03/12/2026)

- **`ID | classificar`** em `### CAMPOS` (campo de opção, contexto ticket): o extrator recebe, na mensagem do usuário,
  `<campos_para_classificar>` com os nomes das opções de cada campo e devolve `classificacoes: [{campo, opcao,
  trecho}]` (o campo é enum dos nomes; a opção é texto). Os campos classificados saem de `dados` (não se perguntam).
- **Verificador** (`app/verificadores/extrator.py`): campo marcado `classificar`, opção na lista dele
  (`validacao._achar_opcao`, nome normalizado), trecho escrito na mensagem, um por campo; senão
  `extrator:descartado:classificacoes.N` com o motivo. Passa como `CampoClassificado` (IDs) na `LeituraVerificada`.
- **Máquina:** `Estado.campos[field_id] = option_id`; o primeiro preenchimento vale, o seguinte só entra com o campo
  vazio; nada é perguntado e a posição não muda. Vai com a transferência ou o encerramento (`_acoes_campos`) e na nota.
- **`| marcar: <campo> = <opção>`** em `### ASSUNTOS`: ao identificar o assunto, a máquina grava a opção, sem LLM.
- **Contexto do campo** (contato ou ticket, lido do banco do helpdesk): campo de contato grava sem `ticketId`.
- **Diagnóstico:** `classificacoes` (`campo`, `opcao`, `gravado`) do turno.
- Casos: 48 (`marcar:`), 49 a 52 (`_config_classificar.txt`).

### Assunto em andamento e a necessidade do cliente (orientação do responsável, 03/12/2026; CB-009)

- **A necessidade contada pelo cliente é solicitação** ("meu maior desafio é perder conversa no WhatsApp"): o extrator
  aponta a resposta da base que trata dela; a máquina responde (`responder_duvida`) e, com o assunto identificado,
  pergunta o "algo mais?" antes de passar ao setor. O narrador mostra que entendeu e redige com a base, sem frase pronta.
- **Pergunta sem resposta com assunto em andamento** (assunto de turnos anteriores): conta como a segunda solicitação
  da conversa → aviso + "posso te transferir?" (`solicitacoes_parciais`, `aguardando_confirmacao`); sim → transfere
  com tudo na nota; não → "algo mais?". Sem assunto em andamento, a pergunta solta sem resposta transfere no mesmo
  turno (exemplo 1 de 03/12).
- Caso 53 (CB-009, `_config_marcar.txt`).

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

- Casos TUR-001 a TUR-006 (seção 5.1) e CB-001 a CB-008 (solicitações da mensagem e pessoa nomeada, desenho de 03/12/2026); `pytest` (suíte inteira, inclusive via HTTP), com embedding e reranker falsos.
- Busca: testes do formato do catálogo e dos tokens exatos; busca no Postgres com pgvector (pulados sem `TESTE_DATABASE_URL`); cada reserva da busca provocada.
- `scripts/rodar_casos.py` com os modelos reais (movimento e JSON 100%, antes e depois).
- `scripts/medir_rag.py` com as bases de `tests/rag/` sempre que mudar embedding, reranker, formato do SOBRE ou prompt do extrator.
- Replay pelo registro (o registro guarda os candidatos mostrados ao extrator).

## Obrigatórios (framework, seção 3.1)

O1 aviso de assistente virtual · O2 pessoa a qualquer momento · O3 só informações do negócio · O4 regra da conexão (janela de 24 h só na API oficial) · O5 modelo reserva por papel · O6 orçamento de tempo (embedding e reranker entram nele) · O7 modelos fixados por versão · O8 resistente a manipulação · O9 limite de consumo · O10 retenção e exclusão (inclui as versões antigas do SOBRE) · O11 estado expira pela regra do cliente · O12 turno como par · O15 métricas por turno · O16 posição só por transição aceita e resposta só pela tabela de respostas, entre os candidatos da busca. Nenhum se desliga por configuração.

Status: pronto (etapas 1 a 4) e busca (2b) no ar em produção. Solicitações da mensagem e estado das solicitações: feitos em 03/12/2026 (fluxo v1.7). `### USUARIOS`: feito em 03/12/2026 no serviço; falta o `userId` no nó Transferencia do n8n. Verificadores (1b, 3b, 4, 6b) e extrator que só traduz: desenhados em 02/12/2026 (fluxo v1.6), aprovados; em construção (1b feito em 02/12/2026).
