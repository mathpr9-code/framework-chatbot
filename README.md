# Framework Chatbot (porte P)

**A framework for WhatsApp pre-service chatbots where the LLM only reads and writes, and every decision is testable code.**

## At a glance

**Problem.** Small businesses get the same WhatsApp questions all day, and the team can only help after asking the basics (tax ID, product, what happened). Plain LLM bots improvise: they invent answers, transfer to the wrong team and behave differently on the same input.

**Solution.** One LLM translates each message into catalog labels, each backed by the customer's literal words. Code verifies that reading, a hybrid search finds the business fact, and a deterministic state machine decides what happens next (ask, answer, transfer, close). A second LLM writes the reply from a structured brief, and its output is checked by code before it is sent.

**Pre-production validation.** Nothing reaches a real customer before it passes Python test suites built for it: a pytest suite for every turn of the conversation, and measurement scripts that run the real models against question sets with the expected answer written beforehand. The method is part of the framework, so every new chatbot goes through the same validation.

| What is validated | How | Result |
|---|---|---|
| Finding the right business answer | 969 test questions across 3 business types, run through the production code path | 95.3% correct |
| Not inventing answers | Same run: wrong answer given when the right one was "I don't know" | 0.7% |
| Every decision of the state machine | pytest suite (conversation cases, verifiers, transitions) | 970+ tests, green before every commit |
| Cost | Model usage per turn, measured in the same runs | ≈ US$ 0.35 per 1,000 turns |

**Stack.** Python (FastAPI) · n8n · PostgreSQL + pgvector · Claude Haiku 5.5 via OpenRouter · Gemini embeddings + reranker · Langfuse · Docker · pytest · Bandit · GitHub Actions

**My role.** I designed the architecture, built the service, ran the measurements that chose each model and deployed it; go-live with the first client is in progress. This repository is the method, written so the next chatbot starts from it.

### Key ideas

- **The LLM translates; code verifies, decides and executes.** Every LLM has a code verifier on its input and output.
- **No judgment from the model.** The extractor returns acts with literal quotes (never "the customer is angry") and does not see the conversation history.
- **Fixed state machine.** Closed positions and a transition table, the same for every client. Only configuration changes.
- **Three-band decisions.** Measured signals decide: clear yes executes, clear no discards, ambiguous follows a predefined safe path, so the same input always gives the same outcome.
- **Measure before choosing.** No model, prompt or search component ships without a test run with criteria written beforehand.
- **Guardrails for the coding agent.** AGENTS.md as the single source of rules (imported by a short CLAUDE.md), path-scoped rules, plans and decisions in their own files, an active plan file and five locks (Claude Code hooks, Git hooks, tests, CI) keep an AI coding agent inside the approved plan.

---

**Em português.** Método para construir chatbots de pré-atendimento no WhatsApp que entendem texto livre, mas em que toda decisão é código testável. É o **porte P** do MP AI Platform: para empresas pequenas que precisam tirar dúvidas, coletar dados e transferir para o setor certo, sem precisar de um agente de IA completo. O texto completo do framework, abaixo e no [`FRAMEWORK.md`](FRAMEWORK.md), está em português.

Framework v2.14 · 30/12/2026 · **este repositório é a versão oficial do framework** · serviço em Python publicado e em validação para o primeiro cliente num helpdesk de WhatsApp (n8n).

---

## Sumário

1. [Para que serve](#1-para-que-serve)
2. [Chatbot ou agente de IA?](#2-chatbot-ou-agente-de-ia)
3. [A arquitetura](#3-a-arquitetura)
4. [Obrigatórios de todo chatbot](#4-obrigatórios-de-todo-chatbot)
5. [Etapa 0: como um chatbot novo nasce](#5-etapa-0-como-um-chatbot-novo-nasce)
6. [Como usar este repositório](#6-como-usar-este-repositório)
7. [Execução pelo agente de código: travas](#7-execução-pelo-agente-de-código-travas)
8. [O que tem aqui](#8-o-que-tem-aqui)
9. [Família MP AI Platform](#9-família-mp-ai-platform)

---

## 1. Para que serve

A maior parte das conversas de WhatsApp de uma empresa pequena começa igual: uma dúvida simples ou um pedido que a equipe só consegue atender depois de perguntar o básico (CNPJ, produto, o que aconteceu). O framework define um chatbot que:

1. **Recebe** o cliente com a voz da empresa e diz que é assistente virtual.
2. **Tira dúvidas** só com as informações do negócio que a empresa escreveu.
3. **Identifica o assunto** e pede os dados que esse assunto exige, com validação (CPF e CNPJ com dígito verificador, opções de uma lista).
4. **Transfere** para o setor certo, com os dados gravados e uma nota pronta para o atendente. Fora do horário, avisa quando a equipe volta.

O que muda de um cliente para outro é **configuração**, não código nem prompt. Uma máquina só atende todos.

## 2. Chatbot ou agente de IA?

A fronteira é decidida antes de qualquer configuração, com 8 perguntas. Um "sim" em qualquer uma manda o cliente para o framework de agentes de IA.

| # | Pergunta |
|---|---|
| 1 | Precisa consultar ou gravar em sistema do cliente (agenda, ERP, boleto, status de pedido)? |
| 2 | A resposta depende do cliente que está falando (o pedido dele, o saldo)? |
| 3 | Há processo com etapas e confirmação (agendar, cancelar, negociar)? |
| 4 | Precisa decidir com regra de negócio (preço, desconto, elegibilidade)? |
| 5 | As informações do negócio não cabem num texto organizado (catálogo grande, muitos documentos)? |
| 6 | Precisa mandar mensagem primeiro (follow-up, campanha)? |
| 7 | Precisa interpretar dado sensível, e não só coletá-lo? |
| 8 | Espera que resolva sozinho a maior parte dos casos? |

O framework também diz, peça por peça, o que vem do framework de IA e o que fica de fora (ferramentas, ações em sistema, API do cliente e simulação de conversa) — [`FRAMEWORK.md`, seção 2.2](FRAMEWORK.md).

## 3. A arquitetura

**Regra de ouro: o LLM traduz; o código verifica, decide e executa.** O código não entende a língua do cliente, e o LLM entende: por isso o extrator traduz a fala do cliente para o código, e o narrador traduz a decisão do código para a fala. São no máximo três chamadas de LLM por turno (extrator, narrador e, só quando sobra trecho sem ligação, o apontador), e nenhuma transferência, gravação, posição ou resposta depende de uma interpretação do modelo.

| Etapa do turno | Onde | O que faz |
|---|---|---|
| 1 Entrada | n8n | Mídia vira texto, buffer junta mensagens em sequência, trava por conversa |
| 2 Interpretar | LLM (extrator, modelo escolhido por cliente) | Traduz a mensagem atual (com a última fala da IA, sem o estado e sem o histórico) em trechos literais, cada um com o ato; JSON estrito num schema só. Não julga nem decide. O código liga cada trecho a um assunto |
| Verificar | código | O trecho está na mensagem? O dado passa no catálogo (dígito verificador, opção da lista)? O alvo está na lista fechada do turno? A transição é permitida? Não passou → descartado |
| 3 Investigar | código + busca | Setor do assunto, dados que faltam, horário e retomada; para dúvidas, **busca híbrida** (palavra, significado e número) nas informações do negócio, com reranker, e o código escolhe entre os 8 candidatos: responde com o que tem, diz o que falta e só pergunta a opção que muda a resposta |
| 4 Resolver | código | Máquina de estados com regras em ordem fixa: `welcome`, `answer`, `ask`, `clarify`, `transfer`, `close` |
| 5 Esclarecer | LLM (narrador, modelo escolhido por cliente) | Recebe da máquina uma **orientação** (passos, dado e motivo, opções, resposta da base como conteúdo) e compõe a fala na voz do cliente; nunca recebe frase pronta. A fala passa por um verificador (bastidor, variável, fato ou número fora da orientação); se falhar, a máquina monta a resposta |
| 6 Transferir e fechar | n8n | Envia, transfere, escreve a nota, grava os campos. Nunca finaliza o ticket |

**Toda LLM tem verificador em código, na entrada e na saída.** Cada LLM tem um papel só (o extrator traduz, o narrador redige, embedding e reranker ordenam) e nada do que ela devolve é usado sem conferência em código. O extrator devolve atos que o cliente fez, com as palavras dele ("pediu uma pessoa", "reclamou", "informou o CPF"), e nunca julgamentos ("irritado") nem decisões (setor, próximo passo). Ele não recebe o histórico da conversa: o que já foi dito vive no estado, em código. O desenho segue o que a indústria e a pesquisa recomendam, com as fontes conferidas no framework ([`FRAMEWORK.md`, seção 3.2](FRAMEWORK.md)):

| Ponto | Base |
|---|---|
| A lógica fica no código; o LLM só interpreta | Rasa CALM; Anthropic, "Building effective agents" (verificações programáticas entre passos); OpenAI, "A practical guide to building agents" (proteções em camadas) |
| A saída do modelo não é confiável | OWASP Top 10 para LLM 2025 (LLM05, LLM06, LLM09); OpenAI e Anthropic: saída estruturada garante a forma, não o conteúdo |
| O modelo oscila mesmo com temperatura 0 | Glossário da Anthropic; Thinking Machines (80 respostas diferentes em 1.000 chamadas iguais) |
| Muitas tarefas por chamada derrubam o acerto | IFScale (NeurIPS 2025), ManyIFEval (EMNLP 2025, Findings), Decomposed Prompting e Least-to-Most (ICLR 2023) |
| O histórico contamina a leitura da mensagem atual | AMEL (2026); "LLMs Get Lost in Multi-Turn Conversation" (ICLR 2026) |
| A busca por significado falha com negação e erro de digitação | NevIR (EACL 2024), CLINC150 (EMNLP 2019); por isso negação, resposta curta e dados são resolvidos em código antes da busca |

**Máquina de estados fixa, igual para todos os clientes.** A conversa tem posições fechadas (abertura, identificando o assunto, coletando dado, escolhendo opção, aguardando confirmação, oferecendo ajuda, transferida, encerrada) e uma tabela de transições: a posição só muda por evento aceito nela ([`FRAMEWORK.md`, seções 8 a 8.2](FRAMEWORK.md)). Por cliente muda só a tabela de respostas e a ordem dos dados.

**A mesma dúvida não paga outra geração.** Quando a pergunta e a informação da base são as mesmas, a fala já aprovada é reaproveitada (seção 7.2). A chave leva tudo o que o narrador recebe; nada é comparado por semelhança.

**Medir antes de escolher.** Nenhum modelo, prompt ou peça da busca entra em produção sem uma rodada de teste no nosso caso, com o critério escrito antes de rodar e o resultado guardado: o teste de conversa (turno a turno, com os modelos reais) escolhe extrator e narrador; a medição da busca (centenas de perguntas-ouro escritas como o cliente escreve, com erro perigoso limitado a 1%) escolhe embedding e reranker. O teste mostra as opções lado a lado; quem decide é o arquiteto, olhando qualidade, custo e budget ([`FRAMEWORK.md`, seção 4.4](FRAMEWORK.md)).

**Tom aprendido das conversas reais, sem fine-tuning.** De 10 a 30 conversas do atendimento humano, anonimizadas, saem o padrão de tom (como comportamento, nunca como frase), as perguntas reais do público e o vocabulário do negócio. Quatro evals provam o resultado: decisão, busca, tom pela régua e uma leitura humana cega em que pessoas do cliente não sabem qual fala é da IA ([`FRAMEWORK.md`, seção 11.2](FRAMEWORK.md)). Por baixo do tom de cada cliente há um **piso de hospitalidade** igual para todos: responder primeiro, não perguntar de novo o que o cliente já disse, variar a fala, ler o momento (pressa, irritação, dúvida) e fechar com a porta aberta, conferido em código por portões e regras de forma ([`FRAMEWORK.md`, seção 11.3](FRAMEWORK.md)).

**A conversa é gerenciada por assuntos.** Cada pedido do cliente vira um assunto, com situação e pontas; um fica ativo por vez e os outros esperam, sem se perder. O modelo só recorta a mensagem em trechos; quem liga cada trecho a um assunto é o código, pelas palavras que o implantador escreveu para cada assunto. O que o código não liga o modelo aponta numa lista fechada, e esse palpite nunca fecha, transfere nem coleta sozinho. Toda pergunta que o chatbot faz vem de um catálogo e fica gravada como expectativa, para que um "ok" depois de "posso ajudar em algo mais?" e um "ok" depois de "posso transferir você?" tenham cada um o seu efeito. Todo turno vai para o Langfuse Cloud ([`FRAMEWORK.md`, seções 4.1.1 e 8 a 8.8](FRAMEWORK.md)).

**Controle do turno: o modelo só traduz.** A pergunta aberta fica no estado; respostas curtas e dados ("sim", "a segunda", CPF, data) são resolvidos por regra antes de qualquer LLM; o extrator devolve trechos literais da fala, que só mudam o estado por ligação conferida em código; a resposta sai de uma tabela de respostas (responde com o que tem e diz o que falta; sem nada a dizer, avisa e transfere), e nada é enviado se o cliente mandou mensagem nova ou um humano assumiu ([`FRAMEWORK.md`, seção 5.1](FRAMEWORK.md)).

**Cada cliente tem a sua arquitetura, montada no quadro na Etapa 0.** A máquina e o fluxo são os mesmos; o que muda são decisões tiradas das informações do cliente: conexão (API oficial, com janela de 24 h, ou espelhamento, sem janela), mensagem de fora do horário, expiração da conversa, mídia, setor regulado, guarda dos dados e modelos ([`FRAMEWORK.md`, seção 4.3](FRAMEWORK.md)).

**Dois modelos de texto.** O framework fixa o papel e o contrato de cada etapa com LLM e trabalha com dois modelos de texto: Claude Haiku 5.5 e Gemini 3.5 Flash-Lite. O de cada papel (extrator, narrador, imagem) é escolhido pelo arquiteto entre os dois, medido com os casos do próprio cliente, e o outro fica como reserva testada. Esforço de pensamento fixo em cada chamada; temperatura e prefill não são parâmetros de nenhum papel; antes de mexer em prompt ou parâmetro, consulta-se o material oficial do modelo ([`FRAMEWORK.md`, seção 4.2](FRAMEWORK.md)).

**Quadro da arquitetura** ([`diagramas/canvas-chatbot.excalidraw.json`](diagramas/canvas-chatbot.excalidraw.json)): o que é peça fixa e o que o cliente preenche, coluna por coluna.

![Quadro da arquitetura](diagramas/canvas-chatbot.png)

**Fluxo, bloco a bloco** ([`diagramas/fluxo-chatbot.excalidraw.json`](diagramas/fluxo-chatbot.excalidraw.json)): cada bloco tem um post-it com papel, entrada e saída, um post-it apontando para o README do bloco e os obrigatórios que ele cumpre.

![Fluxo do chatbot](diagramas/fluxo-chatbot.png)

Os arquivos `.excalidraw.json` são a fonte e abrem em [excalidraw.com](https://excalidraw.com) ou no VS Code (extensão Excalidraw). Neste repositório, os dois são gerados por [`scripts/diagramas/`](scripts/diagramas/), que recusa texto fora da caixa e caixa sobreposta. As imagens são só prévia.

**Decisão por sinais em três faixas.** Toda decisão que muda o caminho do cliente sai de sinais medidos em código (nota do reranker, catálogo em código, nome escrito), não do julgamento do modelo. Clara a favor, executa; clara contra, descarta; ambígua, segue um caminho seguro definido antes (perguntar o assunto, "não tenho essa informação" e transferir, campo vazio). A mesma leitura e os mesmos sinais dão sempre a mesma decisão, e o replay refaz a decisão com as notas gravadas ([`FRAMEWORK.md`, seção 3.3](FRAMEWORK.md)).

## 4. Obrigatórios de todo chatbot

Dezoito regras que valem para todo chatbot, sem configuração para desligar. Cada uma tem um bloco dono, uma prova na suíte de testes e uma linha no gate ([`FRAMEWORK.md`, seção 3.1](FRAMEWORK.md)).

| | Obrigatório | Origem |
|---|---|---|
| O1 | Diz que é assistente virtual na primeira mensagem | Transparência (AI Act, art. 50) |
| O2 | Fala com uma pessoa a qualquer momento, sem precisar dar dados antes | Decreto de SAC nº 13.135/2026 |
| O3 | Responde só com as informações do negócio; não é assistente de uso geral | Política da Meta para IA no WhatsApp |
| O4 | Respeita a regra da conexão: janela de 24 h na API oficial; sem janela no espelhamento | Regra da API oficial da Meta |
| O5 | Modelo reserva por papel, trocado só em indisponibilidade | Confiabilidade |
| O6 | Orçamento de tempo por chamada e por turno | Confiabilidade |
| O7 | Modelos fixados por versão; troca só com medição antes e depois | Confiabilidade |
| O8 | Resistente a manipulação e a vazamento do prompt | OWASP LLM 2025 (LLM01, LLM07) |
| O9 | Teto de consumo por mensagem, por conversa e por empresa | OWASP LLM 2025 (LLM10) |
| O10 | Prazo de guarda e exclusão dos dados da conversa | LGPD |
| O11 | Estado expira pela regra do cliente (24 h na oficial, prazo definido no espelhamento) | Operação |
| O12 | Turno como par: "sim" só vale junto da pergunta que ele responde | Operação |
| O13 | Cliente nunca sem resposta: erro vai para um ramo de falha | Operação |
| O14 | Toda mensagem tem resposta (figurinha, documento, localização…) | Operação |
| O15 | Métricas por turno para a revisão mensal | Operação |
| O16 | O estado, por assunto, só muda por ligação conferida ou guarda satisfeita; a resposta só sai da tabela de respostas | Controle do turno |
| O17 | Toda LLM tem verificador em código na entrada e na saída; o extrator só traduz, sem julgar nem decidir | OWASP LLM 2025 (LLM05, LLM06, LLM09) |
| O18 | Langfuse Cloud em todo turno: sessão por conversa, trace por turno, observação por etapa, oito scores gravados pelo código, prompts por rótulo | Sem ele não dá para abrir a conversa, comparar versões nem medir a tradução e a ligação |

## 5. Etapa 0: como um chatbot novo nasce

Nenhum chatbot entra no ar sem passar pela Etapa 0 e pelo gate dela ([`FRAMEWORK.md`, seção 12](FRAMEWORK.md)).

| Passo | O que acontece | Sai daqui |
|---|---|---|
| 0.1 Escolha | As 8 perguntas | Chatbot ou IA, por escrito |
| 0.2 Pasta e quadro | Pasta do cliente com a cópia do quadro | `canvas-chatbot.excalidraw.json` do cliente |
| 0.3 Descoberta | Negócio, público, atendimento, informações, riscos e sucesso, uma pergunta por vez; pedido das conversas reais | `PRODUCT.md`, conversas de referência |
| 0.4 Responsabilidades | Chatbot × equipe, situação por situação | `responsabilidades.md` aprovado pelo cliente |
| 0.5 Conteúdo | Assuntos → setor → termos → dados, tabela de respostas, padrão de tom tirado das conversas | `campo-prompt.txt`, `respostas.yaml`, `padrao-de-tom.md` |
| 0.6 Arquitetura e modelos | Quadro preenchido; modelo de cada papel escolhido pelo arquiteto (arquitetura, desafio, budget) | `parametros.md` |
| 0.6b Medição | Cada escolha passa pela rodada com os casos e as perguntas do cliente, critério escrito antes | `medicoes/<data>/` |
| 0.7 Fluxo | Fluxo padrão conferido; parâmetros de cada bloco | `parametros.md` |
| 0.8 Teste de mesa | No mínimo 8 conversas escritas com o cliente, anotadas turno a turno; evals E1 a E4 | Casos de teste verdes, leitura cega aprovada |
| 0.9 Gate | Checklist, incluindo os obrigatórios O1–O18 | `gate-0.md` assinado |

## 6. Como usar este repositório

1. **Leia o [`FRAMEWORK.md`](FRAMEWORK.md).** É o texto completo: princípios, obrigatórios, seis etapas do turno, movimentos, estado, regras de transferência, formato das informações do negócio, core e persona, Etapa 0.
2. **Abra um agente de código** (Claude Code, por exemplo) no repositório do serviço que implementa a máquina, com o framework em `docs/framework/` (trazido por [`trazer_framework.py`](modelos/execucao/scripts/trazer_framework.py)), e cole o [prompt de partida](prompts/partida.md). Ele conduz a Etapa 0 um passo por vez e para em cada saída para aprovação.
3. **Na descoberta (passo 0.3)**, o agente usa o [prompt de descoberta](prompts/descoberta.md) e escreve o `PRODUCT.md`.
4. **Preencha os modelos** de [`modelos/cliente/`](modelos/cliente/) na pasta `clientes/<slug>/`: `PRODUCT.md`, `responsabilidades.md`, `campo-prompt.txt`, `padrao-de-tom.md`, `perguntas-ouro.jsonl` (o `respostas.yaml` é gerado do `campo-prompt.txt`; seção 10.2), `parametros.md` e `gate-0.md`.
5. **Antes do primeiro passo de código**, instale a execução de [`modelos/execucao/`](modelos/execucao/) (seção 7 abaixo).
6. **Antes de mexer num bloco do fluxo**, leia o README dele em [`blocos/`](blocos/). Bloco novo ou mudado só depois de desenhado no quadro e aprovado.

A configuração inteira de um cliente cabe num campo de texto com seções. Exemplo completo e válido em [`modelos/cliente/campo-prompt.txt`](modelos/cliente/campo-prompt.txt):

```txt
### ASSUNTOS
Orçamento ou compra → Comercial | termos: orçamento, cotação, comprar, preço | pedir: CNPJ
Equipamento com defeito → Suporte | termos: defeito, parou, não liga, quebrou | pedir: CNPJ, texto

### SETORES
2001 Comercial (geral) | seg-sex 08:00-18:00
2002 Suporte | seg-sex 08:00-18:00
```

## 7. Execução pelo agente de código: travas

Regra escrita no CLAUDE.md orienta, mas não impede: em vários projetos o agente fugiu do plano, mexeu em prompt para corrigir erro de arquitetura e abriu passos que ninguém aprovou. Por isso todo projeto feito com este framework tem ([`FRAMEWORK.md`, seção 15](FRAMEWORK.md)):

- **instruções em três camadas** (seção 15.1): o `AGENTS.md` traz as regras de toda sessão, para qualquer agente, e um mapa de onde está cada coisa; o `CLAUDE.md` começa com `@AGENTS.md` e só acrescenta o que é do Claude Code (os dois juntos: até 200 linhas, padrão da Anthropic); regras de uma parte do código ficam em `.claude/rules/` e carregam só quando o agente mexe nela; planos aprovados, decisões, histórico e pendências ficam em `docs/` e são abertos quando o assunto aparece;
- **plano ativo em arquivo** (`docs/plano-ativo.json`): passo, tipo (`construcao`, `correcao`, `medicao`), proposta com contexto (o quê, por quê, o que verificou, o que testou, o que muda), causa na correção, arquivos permitidos, critério escrito antes, evidência e estado (`planejado` → `implementado` → `validado` → `autorizado`), que só o responsável muda;
- **regra 16, perguntar com contexto, corrigir na causa, sem remendo**: nada fora do passo ativo sem proposta e sem o sim, que é a palavra `autorizo` escrita pelo responsável no plano; toda correção segue o rastro do turno até a etapa onde o erro nasceu e começa por um caso da suíte; nenhum `if` para um caso, `except` que engole erro, valor fixo para passar teste ou ajuste de prompt para tapar erro de código. É trava, não lembrete;
- **regra 17, o comando que é do responsável, ele roda**: instalar o que é protegido, enviar ao GitHub, deploy, banco, n8n e segredos. O agente entrega o comando pronto, diz onde rodar e o que deve aparecer; testes, conferências e auditoria ele mesmo roda;
- **cinco travas**:

| Trava | O que bloqueia |
|---|---|
| T1 Plano ativo | Sem passo em execução, nada se edita; plano ilegível, tudo para. Plano que muda é substituído em arquivo novo, nunca editado. No início da sessão, diz qual plano vale e avisa se o local está atrás do GitHub ou tem commits não enviados |
| T2 Hooks do Claude Code | Edição sem o `autorizo` ou fora do passo, também pelo terminal, em Bash e em PowerShell (redirecionamento, `sed -i`, `cp`, `rm`, heredoc, `Set-Content`); ferramenta externa fora do passo (MCP que muda, banco, envio por HTTP); leitura das chaves; mudança no plano, no CLAUDE.md e nas travas; `--no-verify`, `core.hooksPath`, push forçado; publicar (todo `git push`, deploy) sem o passo `autorizado`; go-live sem a auditoria aprovada do commit |
| T3 Hooks do Git | Commit com testes vermelhos, com arquivo fora do passo, sem `Passo: <id>` na mensagem ou com co-autoria que não seja a do autor; e, pela regra 16, com `ruff` sujo, passo sem proposta ou sem o `autorizo`, correção sem causa ou sem caso novo na suíte, ou marcador de remendo (`TODO`, `FIXME`, `HACK`, `XXX`, gambiarra, `except …: pass`) no código |
| T4 Testes das travas | Prova que cada trava bloqueia de verdade, com a entrada real do hook |
| T5 CI no GitHub | Repete tudo fora do alcance do agente |

**Auditoria antes do go-live** (seção 15.3): `python scripts/auditar.py` roda todas as conferências num comando e grava o registro do commit só com tudo verde; sem ele, o deploy é recusado.

**Stack e estrutura padrão** (seção 15.8): Python, `pytest` obrigatório, Bandit (segurança do código, no editor e no CI), `ruff` (código limpo, regras no `pyproject.toml`) e `requirements.txt` com versão fixa; `CLAUDE.md` e `.claude/` (settings e hooks) na raiz, com `docs/plano-ativo.json`, `.githooks/`, `.github/workflows/`, `.vscode/` e `.gitignore`. O `tests/test_arquitetura.py` confere tudo isso.

**Ambiente** (seção 15.8): Linux; no Windows, dentro do WSL 2, com o projeto na pasta do Linux e um `.venv` por projeto. Versão fixa e a mais recente no PyPI; o início da sessão avisa quando o ambiente não bate.

**Depuração** (seção 15.7): todo erro vira caso da suíte; o agente roda `pytest -x -l --tb=long` e aponta o arquivo e a linha do ponto de parada; o responsável depura no VS Code com as extensões Python, Python Debugger e Bandit (painel Testes → Depurar teste).

Modelos prontos e testados (421 provas) em [`modelos/execucao/`](modelos/execucao/), em Python puro (Linux, WSL e CI).

## 8. O que tem aqui

```txt
FRAMEWORK.md              o framework completo (v2.14): é aqui que se edita
docs/partes/              o mesmo texto, uma parte por seção (gerado por scripts/dividir_framework.py)
prompts/                  gerados do FRAMEWORK.md, pelo mesmo script
  partida.md              prompt de partida: o agente conduz a Etapa 0
  descoberta.md           prompt de descoberta (passo 0.3)
scripts/diagramas/        geradores dos dois quadros
diagramas/
  canvas-chatbot.excalidraw.json   quadro da arquitetura (template)
  fluxo-chatbot.excalidraw.json    fluxo bloco a bloco, com post-its
  *.png                            prévias para leitura no GitHub
blocos/                   um README por bloco do fluxo: papel, entra, sai, nós, regras, erros, testes, obrigatórios
modelos/cliente/          arquivos que cada cliente preenche na Etapa 0
modelos/execucao/         AGENTS.md, CLAUDE.md curto, a árvore do projeto, regras por caminho, planos, decisões, plano ativo e as travas T1 a T5, com os testes que as provam
```

## 9. Família MP AI Platform

| Porte | Para quem | Repositório |
|---|---|---|
| **P · Chatbot** | Empresa pequena: dúvidas, coleta de dados, transferência | este |
| M e G · Agentes de IA | Atendimento que consulta sistemas, executa processos e resolve sozinho | [MP-AI](https://github.com/mathpr9-code/MP-AI) |
| Plataformas | Framework para construir plataformas | [framework-plataformas](https://github.com/mathpr9-code/framework-plataformas) |

---

Criado por **Matheus Pereira Ribeiro** ([@mathpr9-code](https://github.com/mathpr9-code)). Licença [CC BY 4.0](LICENSE.md): pode usar e adaptar, com crédito.
