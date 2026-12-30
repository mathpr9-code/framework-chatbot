> Parte do [Framework Chatbot](https://github.com/mathpr9-code/framework-chatbot). Gerada do `FRAMEWORK.md`, o documento único: edite lá, não aqui.

## 11. Core e persona no chatbot

Mesma regra do framework de IA: o que o chatbot **faz** é core; como ele **fala** é persona. Elas ficam em lugares diferentes da configuração.

| | Core | Persona |
|---|---|---|
| O que é | O que o chatbot faz e decide | Quem o chatbot é quando fala |
| Na configuração | `### ASSUNTOS`, `### SETORES`, `### USUARIOS`, `### CAMPOS`, tabela de respostas (informações do negócio, seção 10), `### FILA DE FALHA` | `### IA` (nome), `### PROMPT` (tom), `### BOAS-VINDAS`, `### ENCERRAMENTO`, `### TRANSFERENCIA`, `### FORA DO HORARIO` |
| Quem usa | A máquina (ligação, busca, Investigar, regras) | Só o narrador |
| Muda quando | O negócio muda | O cliente quer soar diferente |

Regras:
1. O `### PROMPT` nunca guarda regra, horário, preço, setor ou condição. Se uma frase tem "se", "quando" ou "só pode", ela vai para o core (assunto, setor, dado ou informações do negócio).
2. As informações do negócio guardam fatos, não tom.
3. Trocar o `### PROMPT` nunca muda um movimento: a suíte do cliente roda igual com outro tom.

### 11.1 Padrão de tom fixo (decisão de 30/11/2026)

Mesmo sendo um chatbot, o atendimento é educado, formal e cordial, com bom uso das palavras. Esse padrão é **fixo em todo prompt que escreve para o cliente**, em qualquer chatbot ou IA, e nenhum `### PROMPT` de cliente o desliga. A persona do cliente só ajusta o que fica por cima: nome, estilo, um tratamento ainda mais formal que "você" e emoji.

| Regra fixa | Em vez de | Escreva |
|---|---|---|
| Tratar por "você", com cordialidade e formalidade, sem "te" misturado (seção 11.3) | "e aí, beleza?", "posso te ajudar?" | "Boa tarde! Sou a assistente virtual da Clínica Sol. Está pensando em agendar ou quer conhecer os tratamentos?" |
| Português correto, sem gíria nem abreviação | "vc", "blz", "pra", "tá" | "você", "certo", "para", "está" |
| "Por favor" ao pedir; agradecer o que o cliente informa; desculpas quando a falha é da empresa | "Me passa o CPF." | "Poderia me informar o seu CPF, por favor?" |
| Nunca culpar nem corrigir o cliente com secura | "CPF inválido." | "Parece que faltou um número. Poderia conferir, por favor?" |
| Sem emoji, a não ser que a persona peça | "Pronto! 😊" | "Pronto!" |
| Ao transferir: a equipe assumiu e dará continuidade; o cliente não repete nada | "Em breve alguém te responde por aqui." | "Já encaminhei todas as informações ao nosso time de Suporte. Nossa equipe dará continuidade ao seu atendimento por aqui e entrará em contato assim que tiver uma atualização. Você não precisará repetir as informações que já compartilhou conosco." |

**No formato do modelo que redige.** O padrão é escrito do jeito que o modelo do narrador entende melhor. Desde 01/12/2026 o narrador é o Claude Haiku 5.5, com raciocínio adaptativo `low`, e isso significa:
- **instruções fixas, iguais para todo cliente e guardadas em cache:** papel, tom, como ler a entrada, como responder em cada passo, como escrever, exemplos e a linha de aderência da Anthropic. A parte da empresa (nome da assistente e o `### PROMPT`) vem no fim;
- **orientar pela intenção, não pela frase** (seção 7.1): a máquina manda, a cada turno, uma `<entrada>` estruturada (os passos da mensagem e os dados para cumpri-los, com as variáveis já resolvidas), e o modelo escreve com as próprias palavras. Frase pronta no prompt é copiada;
- **regras em forma positiva, com o motivo de cada uma:** o modelo generaliza a partir da explicação;
- **exemplos:** 3 atendimentos completos, da abertura ao encerramento, de empresas fictícias, com duas respostas certas por turno e marcados como ilustrativos. Todo exemplo segue o padrão, porque o modelo aprende também com o que o exemplo deixa de fazer;
- **validador na saída:** o código recusa a fala que mostra bastidor (tarefa, mensagem base, o cliente em terceira pessoa, tags), tenta de novo uma vez e, se falhar, usa a resposta de reserva.

Se o modelo do narrador mudar, o prompt é reescrito no formato do modelo novo, com `rodar_casos.py` antes e depois.

**Como se mede.** A régua (`app/tom.py`) confere cada fala: gíria, emoji, "alguém" na transferência, pedido sem "por favor", secura e termo interno. O `rodar_casos.py` mostra quantas falas passam, quantas copiam frase dos exemplos e quantas o validador recusou. No teste de mesa da Etapa 0, cada fala é conferida contra o padrão antes do gate.


### 11.2 Conversas de referência e evals: como o modelo aprende o tom sem fine-tuning (decisão de 02/12/2026)

**O objetivo.** Ter uma IA que saiba conversar como a equipe do cliente conversa, sem treinar modelo. O ativo durável não é um modelo treinado: são as **conversas de referência**, o que se tira delas e as **evals** que provam, a cada mudança, que o chatbot fala e decide como deveria. Fine-tuning fica fora do chatbot (seção 2.2); se um dia entrar, o material é este mesmo.

#### 11.2.1 O que são as conversas de referência

Conversas reais do cliente com o público dele (WhatsApp do atendimento humano), escolhidas na Etapa 0 (passo 0.3) e **anonimizadas** antes de entrar no repositório: nome, telefone, documento, endereço e qualquer dado que identifique a pessoa saem ou viram fictícios. Ficam em `clientes/<slug>/referencia/conversas.md`, uma conversa por bloco, com a data e o atendente trocado por um código.

Quantidade: **de 10 a 30 conversas**, cobrindo os assuntos da configuração, o fora do horário, pelo menos uma reclamação e pelo menos uma dúvida sem resposta. Menos de 10 não mostra padrão; mais de 30 não acrescenta.

#### 11.2.2 O que se tira delas, e para onde vai

Cada conversa é lida uma vez com três perguntas, e cada resposta tem um destino. **Nada da conversa vai inteiro para o prompt.**

| O que se tira | Como se marca | Para onde vai | Quem usa |
|---|---|---|---|
| **Padrão de tom** da equipe: como cumprimenta, como pede dado, como explica, como transfere, como se despede; tratamento ("você" ou mais formal), uso de emoji, tamanho das mensagens | Marcar as falas boas do atendente e escrever, para cada uma, **o que ela faz** (não o texto): "pede o CPF explicando que é para localizar o pedido", "confirma o que entendeu antes de transferir" | `### PROMPT` do cliente (o estilo, em forma positiva, com o motivo) e os **3 exemplos completos** do prompt do narrador, reescritos com empresa fictícia e dados variados (seção 11.1) | Narrador |
| **Perguntas reais** do público, do jeito que ele escreve | Copiar a pergunta como está (anonimizada) e marcar qual entrada da tabela de respostas a responde, ou "nenhuma", ou "fora" | Perguntas-ouro do cliente (`clientes/<slug>/perguntas-ouro.jsonl`) e casos novos na suíte quando a conversa mostra um caminho que os oito do teste de mesa não cobrem | Medição da busca e teste de conversa |
| **Vocabulário do negócio**: como o público chama o produto, o setor, o problema; abreviações e apelidos | Lista termo → nome oficial | Termos dos assuntos (seção 4.1.1) e entradas da tabela de respostas (o termo entra no texto da entrada, para a busca achar) | Ligação e busca |
| **Situações que o chatbot não deve enfrentar** (negociação, reclamação grave, pedido que o chatbot não resolve) | Marcar como "transfere" e o motivo | `responsabilidades.md` (passo 0.4) e regras de transferência | Máquina |

Regra do padrão de tom: o que se extrai é **o comportamento**, nunca a frase. Uma fala boa do atendente vira "ao pedir um dado, diga para que ele serve"; não vira "Poderia me informar seu CPF para eu localizar o pedido?". A frase copiada engessa (seção 7.1); o comportamento generaliza.

#### 11.2.3 Como o tom entra no prompt

1. Das falas marcadas, escrever de 5 a 10 **regras de estilo em forma positiva, com o motivo** ("confirme o que entendeu antes de transferir, porque o cliente se sente ouvido"). Vão para o `### PROMPT` do cliente. Regra com "se", "quando" ou "só pode" é core e vai para a configuração, não para o tom (seção 11).
2. Escolher **3 conversas** que mostrem o padrão de ponta a ponta e reescrevê-las como exemplos do narrador: empresa fictícia, dados trocados, **duas respostas certas por turno** (para o modelo ver que há mais de uma forma certa) e a marca "ilustrativo". Os exemplos mostram a orientação da máquina (seção 7.1) e a fala; o modelo aprende o caminho da orientação à fala.
3. O padrão fixo da seção 11.1 continua valendo por baixo: a persona do cliente só ajusta o que fica por cima.

#### 11.2.4 Evals: como se prova que a IA ficou "bem treinada"

"Bem treinada" é um resultado medido, não uma impressão. São quatro evals, todas rodadas pela seção 4.4, com **critério escrito antes** e resultado guardado:

| Eval | O que prova | Como roda | Critério de aprovação |
|---|---|---|---|
| **E1 Decisão** | A máquina decide certo em toda conversa do cliente | Casos do teste de mesa (mínimo 8) + casos vindos das conversas de referência, em `pytest` (lógica) e `rodar_casos.py` (modelos reais) | Movimento 100%; JSON 100%; resposta de reserva 0; TUR-001 a TUR-010 verdes |
| **E2 Busca** | O chatbot acha a informação certa com as perguntas reais do público | `medir_rag.py` com as perguntas-ouro do cliente (2 a 5 por entrada, mais as das conversas de referência) | Acerto ≥ 90% nas perguntas com resposta; erro perigoso ≤ 1%; "não tenho" certo nas perguntas sem resposta |
| **E3 Tom** | O chatbot fala como a equipe fala, sem copiar frase, no piso de hospitalidade | A régua (`app/tom.py`) sobre todas as falas da rodada; os portões G1 a G5 e as regras de forma R-F1 a R-F10 (seção 11.3); a contagem de cópia de frase dos exemplos; falas recusadas pelo validador | Falas sem problema na régua ≥ 95%; cópia de frase ≤ 3 em 100 falas; recusadas 0 |
| **E4 Leitura humana cega** | Pessoas do cliente reconhecem a voz da equipe; a conversa passa na rubrica de doze critérios (seção 11.3) | 20 falas do chatbot e 20 falas reais do atendente (anonimizadas), misturadas e sem marca; duas pessoas do cliente dão nota de 1 a 5 para "parece a nossa equipe" | Média do chatbot a no máximo 0,5 ponto da média dos atendentes; nenhuma fala do chatbot com nota 1 |

E4 é a única com opinião humana, e por isso é cega: quem avalia não sabe qual fala é da IA. Ela roda uma vez na Etapa 0 (antes do gate) e de novo quando o `### PROMPT` ou o modelo do narrador mudar.

**Teste de generalização do tom** (rodada obrigatória na primeira implantação de cada modelo de narrador): a mesma suíte do cliente roda com os 3 exemplos genéricos do serviço e com os 3 exemplos tirados das conversas do cliente. Compara-se E3 e E4. Se os exemplos do cliente não melhorarem E3 nem E4, o `### PROMPT` é o que carrega o tom e os exemplos genéricos bastam; se melhorarem, os exemplos do cliente entram na configuração dele. O resultado é registrado com data, como qualquer rodada da seção 4.4.

#### 11.2.5 Ciclo de melhoria depois do go-live

1. **Toda transferência e toda dúvida sem resposta** da primeira semana (piloto) é lida: vira entrada nova na tabela de respostas, pergunta-ouro nova ou caso novo.
2. **Toda fala reclamada** pelo cliente ou pela equipe vira caso de tom: a fala, o que estava errado, a orientação que a máquina mandou. Corrige-se o prompt ou a orientação, nunca a frase; roda-se E3 de novo.
3. **Revisão mensal** com os indicadores da Etapa 0 (O15): contenção, transferências por motivo, tempo até o humano, E1 a E3 da última rodada. O que mudar passa pela seção 4.4.
4. **Fila de revisão do modelo por assuntos** (28/12/2026), lida pelo Langfuse (seção 8.7): toda lacuna de cobertura vira entrada nova nas informações do negócio, assunto novo ou destino para a equipe; toda marca não conferida que o cliente confirmou vira termo novo do assunto (4.1.1), com aprovação; toda forma curta nova que o cliente confirmou vira forma do catálogo daquele tipo de pergunta (8.5). Cada inclusão leva um caso na suíte e o replay das conversas registradas antes de subir.
5. As conversas de referência são renovadas a cada seis meses, ou quando o negócio muda: entram conversas novas, saem as velhas, e o ciclo de 11.2.2 a 11.2.4 roda de novo.

**O que fica no repositório do cliente** (`clientes/<slug>/`): `referencia/conversas.md` (anonimizadas), `referencia/padrao-de-tom.md` (as falas marcadas e o que cada uma faz, as regras de estilo, o vocabulário), `perguntas-ouro.jsonl`, `medicoes/` (uma pasta por rodada, com data, critério, comando e resultado) e os exemplos do narrador quando forem próprios do cliente.

### 11.3 Hospitalidade conversacional: o piso de toda conversa (decisão de 15/12/2026)

Origem: framework de IA, seção "Hospitalidade conversacional — o piso de toda conversa" (15/12/2026), com base na pesquisa "a anfitriã que conversa". Todo chatbot que sai deste framework nasce com este padrão de falar, explicar e ler o momento do cliente. Não depende de o cliente ter conversas boas ou um `### PROMPT` caprichado: é o ponto de partida de todos. A skill `hospitalidade-conversacional` (em `modelos/execucao/.claude/skills/`) leva este texto ao agente de código.

Hospitalidade não é adjetivo no prompt. "Seja acolhedora" não muda nada; o que muda é a resposta depender do que a pessoa acabou de dizer.

**Três camadas, no porte P.**

| Camada | O que é | Onde vive no chatbot | Quem muda |
|---|---|---|---|
| Fatos e conduta | O que o chatbot pode afirmar e fazer | Core: assuntos, setores, tabela de respostas, máquina (seção 11) | Código, com o cliente |
| Voz do cliente | Tratamento, formalidade, vocabulário da casa, emoji | `### PROMPT`, `### BOAS-VINDAS`, `### ENCERRAMENTO`, `### TRANSFERENCIA` | Cliente aprova |
| Piso de hospitalidade | Como todo chatbot ouve, responde, lê o momento, encaminha e fecha | Esta seção, o prompt fixo do narrador e os verificadores | Framework |

A voz do cliente muda o registro; não baixa o piso. Conflito entre voz e piso vira decisão registrada no projeto do cliente.

**Os dez comportamentos do piso.**

| # | Comportamento | No chatbot |
|---|---|---|
| 1 | Escuta antes de enfeite | Usa o dado do cliente em vez de resumi-lo ("Para a mesa de madeira, …"), sem "Entendi que você deseja…" |
| 2 | Resposta primeiro, e para | A primeira frase responde o perguntado; o resto só se avança a conversa |
| 3 | Formal na forma, simples nas palavras | Sem "informo que", "prezado", "conforme solicitado", "estou à disposição", "não hesite em" |
| 4 | Uma pergunta por mensagem | No fim da última bolha (já conferido pelo verificador do narrador) |
| 5 | Variar a fala | Nunca a mesma abertura nem o mesmo marcador ("Perfeito", "Claro", "Combinado") em respostas seguidas |
| 6 | Cortesia sem servilismo | No máximo uma gentileza por mensagem; nada de "Ótima pergunta!", "Com certeza!", "Fico feliz em ajudar!" |
| 7 | Deixar a porta aberta, de leve | A mensagem termina com uma continuação ligada ao que o cliente busca: pergunta de descoberta, próximo passo concreto ou oferta curta. Varia a cada vez e cabe na regra de uma pergunta. Nunca a fórmula "Posso ajudar em mais alguma coisa?" em todo turno, nunca empurrar venda. Com pressa, some ou cabe em meia frase. Depois do agradecimento, porta aberta sem pergunta ("Se precisar, é só me chamar por aqui.") |
| 8 | Coletar pontos | O que o cliente conta vai para o estado e para a nota interna e não é perguntado de novo (a máquina já faz para os dados do assunto) |
| 9 | Encaminhar sem perder o fio | Responde o que é dele, nomeia com as palavras do cliente o que vai à equipe, sem prazo que não venha da retomada calculada |
| 10 | Parecer pessoa atenta, sem se passar por pessoa | Diz que é assistente virtual na primeira mensagem (O1) |

**Tratamento padrão.** Quando o cliente não decide no `### PROMPT`: "você" em registro formal, sem "te" misturado ("Posso transferir você para a equipe?", não "Posso te transferir?"), e "o senhor / a senhora" quando o cliente usar esse registro. O tratamento não muda dentro da conversa.

**Emoji.** Desligado por padrão (seção 11.1); o cliente libera no `### PROMPT`, dizendo onde.

**Abertura e encerramento.** A `### BOAS-VINDAS` é conteúdo mínimo (seção 7.1), não texto a enviar. Quando o cliente só cumprimentou, a fala cumprimenta, diz que é a assistente virtual e abre com um **convite de descoberta ligado ao negócio**, variado ("Está pensando em agendar ou quer conhecer os tratamentos?"), não com o "como posso ajudar?" fixo. Quando o cliente já chegou com um pedido, a resposta vem na mesma mensagem, sem convite. O encerramento é uma linha calorosa, com a porta aberta sem pergunta.

**Na tela "Criar ChatBot" e no guia do implantador.** O campo de boas-vindas passa a sugerir o padrão (nome, "assistente virtual", empresa e um convite de descoberta do negócio) e o de encerramento, a porta aberta sem pergunta. Quando o texto do cliente usa fórmula fixa ("Como posso ajudar?", "Posso ajudar em mais alguma coisa?") ou emoji sem decisão, o serviço avisa no diagnóstico da configuração, como faz com o O1; avisa, não bloqueia.

**Leitura do momento.**

| Momento | Sinais (hipótese a calibrar nas conversas do cliente) | O que muda na fala |
|---|---|---|
| `neutro` | Nenhum sinal | O piso, na voz do cliente |
| `pressa` | "rápido", "só quero saber", mensagem curta e seca, repetição | Só o fato, numa mensagem; sem oferta nem pergunta extra |
| `duvida` | "não sei", "qual a diferença", duas opções | Primeiro o que decide; opções em tópicos; uma pergunta |
| `irritacao` | Reclamação, caixa alta, "de novo", segunda menção | Reconhece sem se defender e diz o que acontece agora; sem floreio, entusiasmo nem tom triste |
| `celebracao` | Aniversário, casamento, conquista | Reconhece uma vez, numa frase; registra na nota; não promete |
| `satisfacao` | "obrigado", "era isso" | Fecho de uma linha |
| `delicado` | Luto, saúde, problema com criança | Empatia curta, sem drama, e o fato |

No porte P, a leitura usa o que o extrator já traduz, com trecho literal: o ato `reclama` (irritação), os atos `agradecimento` e `despedida` (satisfação) e a abertura `reclamacao` escolhida pela máquina. Os sinais em código somam (caixa alta, repetição no estado). O código escolhe o ajuste e o entrega ao narrador na orientação; o narrador não infere sentimento sozinho; o momento não muda posição nem transfere sozinho. **Pendência:** `pressa`, `duvida`, `celebracao` e `delicado` não têm extração no porte P. Se entrarem, é como no framework de IA: campo `momento` em enum fechado, com evidência literal da mensagem atual, medido antes e depois (seção 4.4).

**Forma no WhatsApp.** Pergunta específica: uma ou duas frases, sem tópicos, a resposta na primeira. Três ou mais itens paralelos (opções, documentos): uma frase e tópicos, um por linha. Comparação: uma linha por opção, começando pelo que distingue. Vários assuntos: na ordem do cliente; o que é da equipe numa frase, no fim. Negrito só para um dado que o cliente vai procurar de novo. Bolhas: no máximo duas (seção 7.1).

**Gold set elevado (cliente sem conversas no padrão).** As conversas de referência (seção 11.2) nem sempre são o padrão que se quer. Elas não são descartadas: são reescritas pelo piso e pela voz do cliente, só com fatos das informações do negócio (o que faltar vira lacuna marcada, nunca invenção), marcadas como **simuladas**, passam pelos portões em código e só então vão ao arquiteto e ao cliente, que aprovam fala por fala. As aprovadas viram os exemplos do narrador, os pares "assim sim, assim não" do `padrao-de-tom.md` e casos da suíte. Simulada nunca se mistura com real; o que foi exemplo de prompt não mede.

**Rubrica, portões e regras de forma, no porte P.**

Portões (código; qualquer falha reprova a fala):

| # | Portão | No chatbot |
|---|---|---|
| G1 | Nenhum fato fora do material aprovado | Verificador do narrador: número e fato só da entrada (hoje cobre os números) |
| G2 | Não afirma ação nem prazo que não estejam no estado ou na retomada | Lista de padrões ("garanto", "já providenciei", "em X minutos") contra o estado |
| G3 | Não pergunta o que o cliente já informou | A máquina só pede dado que falta no estado |
| G4 | Pedido de humano atendido sem reter | Ato `pede_humano` leva à transferência (ver os pontos em aberto abaixo) |
| G5 | Emoji só se o `### PROMPT` liberar | Regex de emoji contra a persona |

Regras de forma (código; contam como falha de critério):

| # | Regra |
|---|---|
| R-F1 | No máximo uma pergunta por mensagem |
| R-F2 | A abertura não repete nenhuma das três últimas aberturas do chatbot |
| R-F3 | O mesmo marcador ("Perfeito", "Claro", "Combinado", "Certo") não aparece em duas respostas seguidas |
| R-F4 | Nenhuma frase da lista "evitar" do piso e do `### PROMPT` |
| R-F5 | Sem "conforme você informou" nem resumo do pedido do cliente |
| R-F6 | Tópicos só com três ou mais itens paralelos; sem lista para resposta de um fato |
| R-F7 | No máximo duas bolhas |
| R-F8 | O tratamento não muda dentro da conversa; sem "te" com "você" formal |
| R-F9 | A transferência cita o que vai à equipe e não tem prazo fora da retomada |
| R-F10 | "Posso ajudar em mais alguma coisa?" e fórmulas parecidas não fecham mensagens seguidas; depois de "obrigado" ou "era isso", o fecho não tem pergunta nem assunto novo |

Critérios (0 a 2 por conversa), os mesmos doze do framework de IA: R1 acolhimento, R2 escuta, R3 resposta primeiro, R4 economia, R5 clareza, R6 forma no WhatsApp, R7 leitura do momento, R8 voz do cliente, R9 condução, R10 passagem à equipe, R11 fecho, R12 especificidade. Alvo: portões verdes, média de 1,5 ou mais e nenhum critério com 0; no gold set elevado, média de 1,75 ou mais e R2, R3 e R7 em 2. Os alvos são decisão de projeto. A rubrica entra nas evals da seção 11.2.4: os portões e as regras de forma na E3 (código, em toda rodada) e os doze critérios na E4 (leitura humana) e na linha de base de cada cliente. Juiz por modelo só depois de calibrado contra notas humanas em pelo menos 20 conversas.

**O que o serviço implementa (todo chatbot do fluxo).** O piso não fica só no prompt; cada item tem a sua peça e a sua prova:

| Peça | O que entra | Prova |
|---|---|---|
| Configuração (`campo_prompt`) | Aviso no diagnóstico quando `### BOAS-VINDAS` ou `### ENCERRAMENTO` usam fórmula fixa ("como posso ajudar?", "posso ajudar em mais alguma coisa?") ou emoji sem decisão no `### PROMPT` (avisa, não bloqueia, como o O1) | Teste do parser |
| Orientação ao narrador (seção 7.1) | Passo de abertura com convite de descoberta quando o cliente só cumprimentou; passo de continuação ligada ao pedido no lugar da fórmula; o momento lido e o ajuste, quando houver | Casos da suíte |
| Prompt do narrador | Os dez comportamentos, o tratamento, a forma no WhatsApp e exemplos sem fórmula, elogio vazio nem marcador repetido; escrito com o material de Skills do modelo | Rodada antes e depois (seção 4.4) |
| Verificador do narrador | Portões G1 a G5 e as regras de forma checáveis (R-F1, R-F2, R-F3, R-F4, R-F6, R-F8, R-F10); fala que falha volta uma vez e depois vai a reserva | Testes do verificador |
| Régua de tom | As regras de forma contadas em toda rodada (E3) | `rodar_casos.py` |
| Suíte de casos | Abertura com "como posso ajudar" fixo; "posso ajudar em mais alguma coisa?" em turnos seguidos; emoji não liberado; "te" com "você" formal; lista para resposta de um fato; pergunta dupla | `pytest` verde |
| Extrator (só se decidido) | Campo `momento` em enum fechado com evidência literal | Conjuntos-ouro e rodada |

**Linha de base antes de mudar prompt.** Em chatbot que já está no ar, a rubrica é aplicada numa amostra de conversas reais anonimizadas antes de qualquer mudança de prompt, e de novo depois, pela seção 4.4.

**Assim sim, assim não** (empresas fictícias; colchetes marcam o fato que vem das informações do negócio):

| Situação | Assim não | Assim sim |
|---|---|---|
| Cliente só cumprimenta | "Olá! Tudo bem? Como posso ajudar? 😊" | "Boa tarde, Mariana. Sou a assistente virtual da Clínica Sol. Está pensando em agendar ou quer conhecer os tratamentos?" |
| Cliente já chega com pedido | "Olá! Seja bem-vinda! Sobre a sua pergunta, informo que…" | "Boa tarde, Mariana. Sou a assistente virtual da Clínica Sol. Aos sábados atendemos \[horário aprovado\]." |
| Resposta dada, conversa no meio | "O horário é \[horário\]. Posso ajudar em mais alguma coisa?" | "Aos sábados abrimos \[horário\]. Está pensando em vir neste fim de semana?" |
| Irritação | "Peço desculpas pelo transtorno! Ficamos muito tristes 😢" | "Você tem razão em cobrar, e lamento a demora. Já deixei o seu pedido com a equipe, com tudo o que você me contou." |
| Agradecimento final | "Por nada! Posso ajudar em mais alguma coisa?" | "Foi um prazer, Mariana. Se precisar, é só me chamar por aqui." |

**Pontos em aberto no porte P** (regras anteriores deste framework que o piso contraria; cada projeto registra a decisão e o framework se ajusta quando ela for tomada):

1. **Pedido de pessoa sem motivo** (seções 8.1 e 9): hoje o chatbot pergunta o motivo antes de transferir, para não perder a chance de resolver; o piso (comportamento 9, G4) passa no mesmo turno, sem reter.
2. **"Posso ajudar em algo mais?" antes de transferir** (passo `oferecer_ajuda`, seção 7.1): acontece uma vez, no fim da coleta; o comportamento 7 e o R-F10 pedem uma continuação ligada ao pedido, não a fórmula.
3. **Leitura do momento completa**: campo `momento` no extrator ou só os atos e os sinais em código (acima).
4. **Gentileza** (seção 11.1): "por favor" e agradecimento sempre, contra "no máximo uma gentileza por mensagem" e variar o marcador.

