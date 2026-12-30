# Framework Chatbot (porte P) — MP AI Platform

Versão 2.14 — 30/12/2026. Este é o texto oficial do framework. Ele mora só no repositório `framework-chatbot`; cada projeto recebe uma cópia para consulta, em `docs/framework/`, com a versão de origem (seção 15.8).

O chatbot é o **porte P** do Framework de Arquitetura Conversacional (v3): um chatbot "esperto", não uma IA. Usa as mesmas seis etapas do turno e os mesmos princípios, mas só as peças que cabem num atendimento de cliente pequeno. A seção 2 diz, peça por peça, o que vem do framework de IA e o que não vem. A seção 12 é a **Etapa 0**, obrigatória para todo chatbot novo.

Novidades da 2.14 (30/12/2026, alinhada ao framework de IA de 30/12): **árvore do projeto** e o framework dentro dele, para consulta (seção 15.8); **plano que muda é substituído** (15.2); **modelo de dados** com dono, responsável, validade e teste de alcance (10.2); **responder com o que tem**: resposta parcial, opção só quando muda a resposta, pergunta repetida explicada de outro jeito (8.4); **replay em lote** com registro da rodada (4.4.1 D); **auditoria antes do go-live** num comando (15.3); **Linux como ambiente** e versão mais recente ao fixar (15.8); **cache da fala** com chave exata (7.2); casos CB-009 e CB-017 a CB-041; e a **regra 17**, os comandos que são do responsável (15.3). Novidades da 2.13 (28/12/2026, alinhada ao framework de IA de 28/12): **a conversa é gerenciada por assuntos** (seções 8 a 8.8): cada pedido do cliente é um assunto, com situação, pontas e fatos ditos, e a conversa guarda o assunto ativo, a última fala e a expectativa aberta; **o Interpretar tem dois passos**: o extrator traduz em trechos literais com ato, sem ver o estado, e o código liga cada trecho (regras A1 a A5, fronteira F4b); o que sobra o modelo aponta numa lista fechada, numa terceira chamada só quando precisa, e o apontamento é **marca não conferida**, que nunca fecha, transfere nem executa; **termos por assunto** escritos pelo implantador em `### ASSUNTOS`, com o passo a passo (seção 4.1.1); **a resposta da base é escolhida pelo Investigar, em código**, sobre a busca; **árvore por assunto** e **lacuna de cobertura**; **catálogo de perguntas** e formas conferidas, com a expectativa gravada antes do envio; **guardas T0 a T8** nas transições (transferência só com aceite conferido ou pedido explícito); **registro do turno só de acréscimo**; **Langfuse Cloud obrigatório** (O18, seção 8.7); medição da tradução e replay das conversas registradas (anexo 4.4.1); casos CB-010 a CB-016; e a **regra 16, perguntar com contexto, corrigir na causa, sem remendo, como trava** (seções 15.2 e 15.3): todo passo nasce com proposta, a correção leva a causa e um caso novo, e o commit é recusado com `ruff` sujo ou remendo no código; o sim é a palavra `autorizo` escrita pelo responsável no passo, e o comando de terminal que escreve passa pela mesma trava da edição. Novidades da 2.12 (15/12/2026, alinhada ao framework de IA de 15/12): **hospitalidade conversacional** (seção 11.3): piso de dez comportamentos em toda conversa (destaque para deixar a porta aberta, de leve), abertura com convite de descoberta no lugar do "como posso ajudar?" fixo, tratamento "você" formal sem "te", emoji desligado por padrão, forma no WhatsApp, leitura do momento com o que o porte P já extrai, gold set elevado, rubrica de doze critérios com portões G1 a G5 e regras de forma R-F1 a R-F10 em código, e os pontos em aberto do porte P; o que o serviço implementa para cada item (configuração, orientação, prompt e verificador do narrador, régua, casos); quadro da arquitetura com o piso na coluna Esclarecer; skill `hospitalidade-conversacional` no modelo de execução. Novidades da 2.11 (09/12/2026, alinhada ao framework de IA de 09/12): **commits** com autor e co-autor no nome do dono do repositório, conferidos pela trava do Git (seção 15.4); **estados do plano** iguais aos do framework de IA (`planejado`, `implementado`, `validado`, `autorizado`, seção 15.2); o **procedimento completo de medição** no anexo da seção 4.4; **dois modelos de texto**, Claude Haiku 5.5 e Gemini 3.5 Flash-Lite, um como reserva testada do outro (seção 4.2); **temperatura e prefill fora de todo papel**, estabilidade pelo esforço fixo por chamada e medida em cinco passagens (seção 3.2); **material da página de Skills como consulta obrigatória** antes de prompt, chamada, schema ou parâmetro (seção 4.2); **saída codificada para o destino** e **confiança declarada pelo modelo nunca decide** (seção 3.2); limiares das faixas em `config/faixas.yaml` (seção 3.3); **etapas do turno numeradas de 1 a 6**, como no framework de IA (1 Entrada, 2 Interpretar, 3 Investigar, 4 Resolver, 5 Esclarecer, 6 Transferir e fechar; seção 5 e quadro); instruções do agente de código no mesmo formato do framework de IA: `docs/plans/` com `handoff.md`, ADR em `docs/architecture/decisions/`, regras do framework uma por etapa no `AGENTS.md` e regra da máquina por caminho (seção 15.1). Novidades da 2.10: **decisão por sinais em três faixas** (seção 3.3): a mesma leitura e os mesmos sinais dão sempre a mesma decisão; e **execução pelo agente de código** (seção 15): depuração da máquina e dos testes no VS Code (15.7); stack e estrutura padrão do repositório, com `pytest`, `requirements.txt`, `CLAUDE.md` e `.claude/` (15.8); organização das instruções em três camadas: AGENTS.md como fonte única, CLAUDE.md que o importa, regras por caminho, planos e decisões em `docs/` (15.1); CLAUDE.md no padrão da Anthropic, plano ativo em arquivo e travas (hooks, Git, testes e CI) que bloqueiam o que foge do plano, com modelos prontos em `modelos/execucao/`. Novidades da 2.9: **solicitações da mensagem** (seções 5.1, 7.1, 8, 8.1 e 9): o chatbot não tem integração com nada e só sabe o que está no campo de prompt; cada pergunta ou pedido da mensagem é investigado sozinho no `### SOBRE A EMPRESA` e recebe um desfecho (respondida, sem resposta, fora do negócio, assunto); responde o que sabe, avisa o que não sabe e, quando há mais de uma solicitação e alguma sem resposta, pergunta "posso transferir você?" antes de transferir; tudo fica no estado da máquina; **pessoa nomeada** (`### USUARIOS`): o cliente pede um atendente pelo nome e a transferência leva o usuário; pergunta fora do negócio é sempre recusa curta, sem transferir (O3, 12.4 e 13 alinhados à 8.1); casos CB-001 a CB-008, com numeração própria do chatbot. Novidades da 2.8: **o LLM traduz; o código verifica, decide e executa** (seção 3.2): cada LLM tem um papel só e verificador em código na entrada e na saída; o extrator traduz a língua do cliente em rótulos do catálogo com trecho literal, **sem julgar nem decidir** (sai o "sentimento"; entra o ato "reclamou", com o trecho), e recebe só a mensagem atual, a última fala da IA e a pergunta aberta; obrigatório O17; três verificadores separados da máquina (contexto, extrator e narrador), com o do extrator lendo a mensagem inteira por conta própria (código + embedding), e a máquina conferindo de novo; princípio 9, "causa, não remendo"; fundamentação com as fontes conferidas. Novidades da 2.7: **o payload do narrador é orientação da máquina, não frase** (seção 7.1); **medir antes de escolher** como etapa obrigatória (seção 4.4 e passo 0.6b); **conversas de referência e evals** (seção 11.2): como o modelo aprende o tom sem fine-tuning e como se prova. Novidades da 2.6: **busca híbrida nas informações do negócio (RAG)** em todo chatbot (seção 10.1): busca por palavra, por significado e por número ou código, reranker e extrator escolhendo só entre os candidatos; formato do catálogo e faixas de tamanho das informações (seção 10); escolha dos modelos da busca por medição. Novidades da 2.5: **máquina de estados da conversa** (seções 8, 8.1 e 8.2): posições fechadas, tabela de transições fixa, schema por posição, regras sem LLM; tabela de respostas com formato (seção 10); Etapa 0, teste de mesa e gate conferindo a máquina; casos TUR-001 a TUR-008; obrigatório O16. Novidades da 2.4: **controle do turno** (seção 5.1): pergunta aberta, caminho por regra antes do extrator, eventos com trecho literal, transições permitidas, tabela de respostas e guarda de envio. Novidades da 2.3: **decisões do cliente** (seção 4.3): conexão do WhatsApp, janela, fora do horário, expiração do estado, mídia e modelos saem das informações do cliente, no quadro da Etapa 0; nada de 24 h fixo. Novidades da 2.2: **nenhum modelo fixo** — cada papel com LLM escolhe o modelo de um catálogo, por cliente, na Etapa 0 (seção 4.2). Novidades da 2.1: **obrigatórios de todo chatbot** (seção 3.1), ligados a bloco, teste e gate. Novidades da 2.0: escolha Chatbot × IA (seção 2), Entrada padrão (seção 6), core e persona (seção 11), Etapa 0 completa com quadro Excalidraw, desenho do fluxo com post-its e README por bloco, prompt de partida e prompt de descoberta (seção 12).

---

## 0. Como usar este framework

1. Todo chatbot novo começa pela **Etapa 0** (seção 12) e só entra em produção depois do gate.
2. O primeiro passo da Etapa 0 é a **escolha** (seção 2.1). Se der IA, este framework para e segue o framework de IA.
3. A arquitetura e o fluxo são **fixos e iguais para todos os clientes**. Por cliente, preenche-se a cópia do quadro, a configuração e os parâmetros dos blocos. Se o cliente pedir uma peça que o quadro não tem, a peça é desenhada no quadro do framework, aprovada e passa a valer para todos, ou o cliente vai para IA.
4. Toda decisão fica em arquivo: no repositório do serviço e neste repositório. Conversa de chat não conta como registro.
5. O que não estiver no material do cliente é pendência, não suposição.
6. Os **obrigatórios** O1 a O18 (seção 3.1) valem para todo chatbot, em todo cliente. Nenhum se desliga por configuração; o que varia por cliente (conexão, setor regulado, retenção) é registrado na Etapa 0.
7. **A construção segue a seção 15**: antes do primeiro passo de código, o projeto recebe o CLAUDE.md curto, o `docs/plano-ativo.json` e as travas T1 a T5, com cada bloqueio provado. Regra escrita orienta; trava bloqueia.
8. **Erro vira caso, corrigido na causa** (regra 16): a correção começa pelo rastro do turno (registro e trace no Langfuse) e termina na etapa onde o erro nasceu, que muitas vezes não é a etapa onde ele apareceu; o caso é escrito nela, antes da correção, e a suíte inteira roda depois. Nada fora do passo ativo se faz sem proposta com contexto e sem o sim do responsável.

### Prompt de partida (cole no agente de código, no repositório do serviço)

```txt
Vamos implantar um chatbot (porte P) seguindo o Framework Chatbot, em docs/framework/.

Cliente: <nome e o que a empresa faz, em uma frase>
Canal: WhatsApp via DeskRio
Contato do cliente: <quem responde pela empresa>
Material disponível: <site, catálogo, PDF, prints de conversa, lista de setores, campos personalizados>

Regras de trabalho:
0. Leia o CLAUDE.md, todas as partes de docs/framework/ e o README de cada bloco em docs/blocks/
   antes de qualquer passo. Confirme listando as seis etapas do turno e os passos da Etapa 0.
1. Execute a Etapa 0 na ordem da seção 12, um passo por vez, e me mostre a saída de cada
   passo antes de seguir. Nada de configuração ou teste antes do passo 0.1 (escolha).
2. Comece pela escolha Chatbot × IA (seção 2.1). Se qualquer resposta apontar para IA,
   pare e me diga qual, com o motivo.
3. Use o prompt de descoberta (seção 12.3) com /grill-me. Classifique cada resposta como
   observada, informada, hipótese ou pendente. Não preencha lacuna com suposição.
4. Crie a pasta clientes/<slug>/ com os arquivos da seção 12.2 e copie o quadro
   docs/framework/diagramas/canvas-chatbot.excalidraw.json para ela.
5. O quadro é sempre .excalidraw.json (JSON do Excalidraw), versionado no Git.
   Nunca SVG nem imagem no lugar dele.
6. A arquitetura e o fluxo são os do framework. Se o cliente precisar de algo fora deles,
   pare e me diga: ou vira bloco novo do framework (com aprovação) ou o cliente vai para IA.
7. Core e persona separados: regra, assunto, setor e dado na configuração; tom só no
   PROMPT e nas mensagens.
8. Teste de mesa (seção 12.6) antes do gate; cada conversa vira caso em tests/casos/.
9. Ao fim de cada sessão, registre onde parou em clientes/<slug>/gate-0.md.
10. Os obrigatórios O1 a O18 (seção 3.1) não se negociam por cliente. Se o cliente pedir
    algo que fere um deles (não dizer que é assistente virtual, não deixar falar com pessoa),
    pare e me diga.
11. Antes do primeiro commit, configure o Git com o nome e o e-mail do autor do repositório
    (não o do agente) e confira com git config user.name. Autor e co-autor são o dono do
    repositório: a mensagem termina com Co-Authored-By no nome e no e-mail dele; nenhuma
    co-autoria do agente, sem link de sessão nem assinatura de ferramenta.
12. Medir antes de escolher (seção 4.4, passo 0.6b): nenhum modelo, prompt ou peça da busca
    entra sem rodada com critério escrito antes e resultado guardado em clientes/<slug>/medicoes/.
13. O payload do narrador é orientação da máquina, nunca frase (seção 7.1): se encontrar
    frase pronta indo ao narrador, ou variável sem resolver, pare e me diga.
14. Peça ao cliente de 10 a 30 conversas reais (seção 11.2), anonimize antes de versionar e
    siga 11.2.2 a 11.2.4: padrão de tom, perguntas-ouro, vocabulário e as evals E1 a E4.
15. O LLM traduz; o código verifica, decide e executa (seção 3.2). Toda LLM tem verificador em
    código na entrada e na saída. Se encontrar campo de julgamento ou de decisão no extrator,
    ou saída de LLM usada sem verificador, pare e me diga.
16. Antes de qualquer código, instale a execução da seção 15: CLAUDE.md curto (até 200 linhas),
    docs/plano-ativo.json e as travas T1 a T5 de modelos/execucao/, e prove cada bloqueio
    (python -m pytest -q tests/test_travas.py). Trabalhe só no passo ativo; o estado de cada passo
    só eu mudo.
17. A conversa é gerenciada por assuntos (seções 8 a 8.8): o extrator só devolve trechos com ato,
    sem ver o estado; o código liga cada trecho (A1 a A5) e o que sobra é marca não conferida, que
    nunca fecha, transfere nem coleta. Escreva os termos de cada assunto pela seção 4.1.1, a partir
    das conversas reais; toda pergunta da fala sai do catálogo (8.5) e vira expectativa antes do envio.
18. Langfuse Cloud desde o primeiro turno de teste (O18, seção 8.7): sessão, trace, observações por
    etapa, agente_id e os oito scores; prompts por rótulo production com reserva no repositório.
19. Regra 16 (seção 15.3): o que não está no passo ativo é proposta com contexto (o quê, por quê,
    o que verificou, o que testou, o que muda) e só se faz com o meu sim; correção segue o rastro
    até a etapa onde o erro nasceu, com causa no passo e caso novo antes; nada de remendo. O meu sim
    é a palavra autorizo, que eu escrevo no campo autorizacao do passo; ok na conversa não libera.
20. Regra 17 (seção 15.3): comando que mexe no que é meu (instalar o que é protegido, enviar ao GitHub,
    deploy, banco, n8n, segredos) você não roda: me entrega pronto, diz onde rodar e o que deve aparecer.
    Testes, conferências e auditoria, você roda.
21. Go-live só com a auditoria aprovada do commit (python scripts/auditar.py) e o passo autorizado por mim.
```

## 1. Para que serve

Desafogar o atendimento humano de clientes pequenos, que não precisam de uma IA completa. O chatbot faz quatro coisas, e só quatro:

1. **Recebe** o cliente com a voz da empresa.
2. **Tira dúvidas** sobre o negócio (endereço, telefone, horário, produtos, perguntas frequentes, passo a passo com vídeo) usando só as informações que o implantador colou na tela. Uma por uma: se a mensagem traz várias perguntas, cada uma é investigada sozinha; responde o que sabe e avisa o que não sabe.
3. **Coleta** os dados que o atendente humano precisaria pedir (CNPJ, nome, produto de interesse), gravando cada um num campo personalizado da Desk.
4. **Transfere** para o setor certo, ou para a pessoa que o cliente pediu pelo nome (`### USUARIOS`), com os dados preenchidos e uma nota interna resumindo a conversa — ou encerra, quando o cliente já foi atendido.

Ele **não tem integração com nada**: só sabe o que está no campo de prompt, e o núcleo de informação é o `### SOBRE A EMPRESA`. Todos os limites do que ele pode fazer (o que responde, para quem transfere, o que coleta) estão no campo de prompt. O que não está lá, ele não sabe: não inventa, avisa que não tem a informação e transfere.

Ele conversa, mas não raciocina sobre processos. Se o cliente precisa de algo além disso (consultar um sistema, negociar, resolver um problema com raciocínio), não é chatbot: é IA, porte M ou G.

## 2. Chatbot ou IA — a escolha e o limite

O chatbot conversa, entende o que o cliente quer, tira dúvidas com o que está escrito nas informações do negócio, coleta os dados certos e entrega para a pessoa certa. Ele não age no mundo: não consulta, não agenda, não calcula, não promete. Esse é o limite, e é a Etapa 0 que decide de que lado o cliente fica.

### 2.1 Teste de escolha (passo 0.1 da Etapa 0)

Uma resposta "sim" em qualquer linha manda o cliente para o **framework de IA**. Todas "não": é chatbot.

| # | Pergunta | Se "sim" |
|---|---|---|
| 1 | O atendimento precisa **consultar ou gravar** em sistema do cliente (agenda, ERP, CRM, estoque, boleto, status de pedido)? | IA: precisa de Investigar com fonte ou de ação |
| 2 | A resposta depende **do cliente que está falando** (o pedido dele, o saldo, a consulta marcada)? | IA |
| 3 | O atendimento tem um **processo com etapas e confirmação** (agendar, alterar, cancelar, negociar)? | IA |
| 4 | A IA precisa **decidir com regra de negócio** além de "qual setor atende e quais dados pedir" (elegibilidade, preço calculado, desconto, prazo)? | IA |
| 5 | As informações do negócio **não cabem** no formato e no tamanho da seção 10 (mais de 15 mil tokens, dezenas de documentos, catálogo que muda toda hora, regra que muda toda semana)? Catálogo pequeno e estável cabe no chatbot | IA: precisa de recuperação sobre fontes maiores ou vivas |
| 6 | O chatbot precisa **mandar mensagem primeiro** (follow-up, lembrete, campanha)? | IA proativa |
| 7 | Há **dado sensível** (saúde, financeiro) que precisa ser interpretado, e não só coletado e entregue? | IA, classe de risco moderada ou alta |
| 8 | O cliente espera que a IA **resolva sozinha** a maior parte dos casos, e não só prepare a passagem para a equipe? | IA |

O resultado fica escrito em `clientes/<slug>/PRODUCT.md`, com a resposta de cada linha. Cliente que começa no chatbot e passa a responder "sim" em alguma linha depois do go-live é candidato a migrar (seção 14).

**Classe de risco.** Pela tabela do framework de IA, o chatbot é sempre classe **baixa**: até duas etapas com LLM, só leitura e transferência, nenhuma integração além da Desk, autonomia N0 a N1. A única linha que sobe é o dado pessoal comum (CPF, telefone, e-mail): o chatbot coleta, e o controle é fixo na máquina (máscara em registro, log e narrador; o valor inteiro só vai para o campo e a nota da Desk). Se a ficha do cliente der moderada ou alta em qualquer outra linha, é IA.

### 2.2 O que vem do framework de IA, peça por peça

| Peça do framework de IA | No chatbot | Por quê |
|---|---|---|
| Etapa 0 obrigatória, com gate | **Entra**, reduzida (seção 12) | Sem desenho e sem limite de responsabilidade, o chatbot vira promessa que a equipe não cumpre |
| Quadro da arquitetura em Excalidraw | **Entra**: template com as peças já escolhidas; por cliente preenche-se a faixa do cliente e o que é ligado ou desligado | As peças do chatbot são fixas; o quadro mostra ao cliente e à equipe o que ele faz e o que não faz |
| Desenho do fluxo, post-it por bloco e README em `docs/blocks/` | **Entra igual** | O fluxo é o mesmo para todos; o README de cada bloco é o que o agente de código lê antes de mexer |
| Entrada padrão (6 passos, mídia M2/M3, buffer B3, trava) | **Entra igual** (seção 6) | É o mesmo fluxo de entrada para IA e chatbot |
| Carregar Contexto (envelope de 8 blocos) | **Entra reduzido**: dado pendente, estado confirmado, histórico recente, informações do negócio, contexto operacional (horário calculado pelo código), lista fechada do turno (seção 8.3) | Não há resumo de janela (conversa curta) nem perfil de domínio separado (as informações do negócio cumprem esse papel) |
| Turno como par (pergunta aberta gravada com a fala) | **Entra**, obrigatório (O12) | "Sim", "o primeiro", "ok" só fazem sentido junto da pergunta. A pergunta aberta é coluna do estado (seção 8) e as respostas curtas são lidas por regra (seção 8.2) |
| Máquina de estado em código; LLM só lê e redige | **Entra**: é o centro do chatbot. Posições e tabela de transições fixas, iguais para todos os clientes (seções 8 e 8.1) | Mesma regra de ouro. Por cliente muda só a tabela de respostas e a ordem dos dados (Etapa 0, passo 0.5) |
| Registro do turno e replay | **Entra** (já existe) | Todo erro precisa ser reexecutado com o mesmo contexto |
| Suíte de erros antes de toda publicação | **Entra** (já existe) | Todo erro vira caso |
| Core e persona separados | **Entra** (seção 11) | Trocar o tom nunca pode mudar uma transferência |
| Construção conversacional (10 etapas, guia de voz, banco de falas, rubrica) | **Entra reduzida**: nome da IA, tom, quatro mensagens fixas e o prompt de comportamento; os diálogos de amostra são o teste de mesa aprovado pelo cliente | O chatbot fala pouco e sempre a partir de um movimento decidido |
| Roteiro de descoberta A a F | **Entra reduzido** (seção 12.3) | Mesmas seis dimensões, com as perguntas que importam para um cliente pequeno |
| Mapa de dados | **Entra reduzido**: uma fonte só, as informações do negócio, com dono, responsável, data e validade; e o que se coleta em cada assunto (seção 10.2) | Não há sistema para consultar |
| Leitura de 50 a 100 conversas reais | **Opcional**: ler de 10 a 20 se houver; não bloqueia o gate | Cliente pequeno nem sempre tem histórico |
| Gold set, evals, juiz, simulação, A/B | **Entra, reduzido** (seções 4.4 e 11.2): o gold set do chatbot são os casos da suíte (teste de mesa) e as perguntas-ouro da busca; as evals são a rodada de conversa e a medição da busca, conferidas por código e pela régua de tom. Juiz LLM só na redação, em amostra e calibrado contra nota humana (seção 8.7). **Não entra:** simulação de cliente e A/B por cliente | O chatbot é pequeno o bastante para a prova ser determinística; o que o modelo aprende do cliente vem das conversas de referência, sem treinar |
| Catálogo de peças e comparação de duas peças por coluna | **Não entra** por cliente | As peças são do serviço, iguais para todos. Mudar peça é mudança do framework, medida e registrada em ADR do serviço |
| Modelos por papel e combinações por tipo de fluxo | **Entra**, por cliente (seção 4.2) | Os dois modelos de texto do framework (Claude Haiku 5.5 e Gemini 3.5 Flash-Lite): o de cada papel é escolhido para o cliente entre os dois, medido com os casos dele e registrado na configuração |
| ADR por escolha | **Só no serviço** | Por cliente não há escolha de peça |
| Recuperação (RAG) | **Entra, só sobre as informações do negócio** (seção 10.1): busca híbrida com reranker, igual para todos | Com a busca, o Investigar escolhe, em código, entre poucos candidatos; o chatbot aguenta até 15 mil tokens de informações |
| Investigar com API ou banco do cliente | **Não entra** | Se precisar, é IA (linha 1 do teste) |
| Ações em sistema e ferramentas | **Não entra** | Se precisar, é IA |
| Ficha de gatilhos | **Só mensagem recebida** | Proativo é IA |
| Calendário operacional | **Entra pelo setor da Desk** (horário do setor) | Feriados ainda pendentes |
| Observabilidade | **Entra igual para todos**: Langfuse Cloud (O18; plano conforme o volume) e o registro do turno | Sem ele não dá para abrir a conversa nem medir |
| Rollout shadow e canary | **Reduzido**: teste de mesa na base de teste (conta de teste do helpdesk), depois piloto de uma semana com revisão diária das transferências | Volume pequeno |
| Matriz de segurança A a J e casos SEC | **Reduzida** ao que o chatbot toca: segredos no dotenvx, token de serviço, dado mascarado, injeção de prompt sem efeito (o LLM não executa nada), duplicata e concorrência, mais os obrigatórios O8 (manipulação e vazamento de prompt), O9 (consumo) e O10 (retenção) | Sem ferramentas, a superfície é pequena, mas vazamento de prompt e consumo valem para qualquer LLM |
| Skills do Matt Pocock, `CLAUDE.md`, plano e handoff | **Entra no repositório do serviço** (já existe); por cliente não há repositório novo | Um serviço para todos |

## 3. Princípios (herdados do framework v3)

1. **O LLM traduz e redige; o código verifica, decide e executa** (seção 3.2). O código não entende a língua do cliente; o LLM entende, e por isso traduz. Nenhuma transferência, gravação, posição ou resposta depende de uma interpretação do modelo, e nada que o modelo devolve é usado sem passar por um verificador em código. Todo LLM tem verificador, sem exceção, e a máquina não confia em LLM: aceita só o que passou pelo verificador e confere de novo as próprias pré-condições.
2. **Contrato fixo por etapa, modelos intercambiáveis.** O papel (extrator, narrador, transcrição, leitura de imagem) e o contrato dele são fixos; o modelo que ocupa o papel é escolhido por cliente, de um catálogo, sem mexer na máquina. Nenhum modelo é chumbado.
3. **Todo erro vira caso da suíte.** `tests/casos/` cresce com a produção e roda antes de todo deploy.
4. **Contexto é requisito, e vive no estado.** Nenhuma mensagem é interpretada solta: o que já foi dito (assunto, dados, posição, pergunta aberta) fica no estado, em código. O extrator recebe só a mensagem atual inteira e a última fala da IA; o estado e o histórico da conversa não vão a ele, porque puxa a leitura da mensagem atual para o que já passou (seção 3.2).
5. **Partida a frio.** Funciona no primeiro dia, sem histórico, sem dataset, sem fine-tuning.
6. **Configuração, não prompt.** O que varia por cliente está na tela da Desk e vai para o banco. O prompt do cliente diz só como a IA fala.
7. **O turno é um par.** Toda fala do chatbot é gravada com o que ela abriu (dado pendente, pergunta de confirmação ou de encerramento); a resposta do cliente é lida contra isso. Resposta curta sem pergunta aberta nunca dispara ação.
8. **Desenho antes da construção.** Nenhum chatbot entra no ar sem a Etapa 0 (seção 12), e nenhum bloco do fluxo muda sem desenho, post-it e README aprovados.
9. **Causa, não remendo.** Erro do modelo não se corrige com ajuste de prompt, que resolve o caso de hoje e quebra outro amanhã. Enxerga-se a causa e resolve-se pela engenharia: tirar atribuição do LLM e pôr verificação em código, pensando em qualquer segmento e em qualquer jeito de escrever.

### 3.1 Obrigatórios de todo chatbot

Regras que todo chatbot cumpre, em todo cliente, sem configuração para desligar. Cada uma tem dono no fluxo (bloco), prova (teste ou caso da suíte) e linha no gate da Etapa 0. Vêm das regras do canal, da lei e das práticas atuais de chatbot (pesquisa de 30/11/2026). Mudar um obrigatório é mudança do framework, aprovada pelo responsável pelo framework.

| # | Obrigatório | Por quê | Bloco | Prova | Situação na implementação de referência (30/12/2026) |
|---|---|---|---|---|---|
| **O1** | **Diz que é assistente virtual na primeira mensagem**, seja qual for o tom configurado. A máquina **não acrescenta** a frase (criaria um contexto esquisito numa abertura que o cliente já escreveu): a `### BOAS-VINDAS` tem de dizer "assistente virtual" (ou "atendente virtual"); se não disser, **a máquina não atende** e devolve como fala o aviso a quem configurou ("Por favor, coloque na abertura (### BOAS-VINDAS) a frase: sou assistente virtual."), sem nenhuma ação. A fala de boas-vindas do narrador sem a frase é recusada: nova tentativa e, depois, a reserva com a mensagem da configuração. **A recepção vale também quando a máquina transfere logo no primeiro contato** (pediu uma pessoa com o assunto, dúvida sem resposta, mensagem longa): a mesma mensagem cumprimenta com a boas-vindas e depois avisa a transferência | Transparência: o AI Act europeu (art. 50, em vigor desde 2/8/2026) exige; no Brasil é boa prática. O erro aparece já no primeiro teste de quem configura | Máquina (Entrada e Esclarecer) | Casos na suíte: configuração sem a frase → aviso, sem ação nem modelo; boas-vindas do narrador sem a frase → nova tentativa e reserva | Feito no serviço (02/12/2026) |
| **O2** | **Pessoa a qualquer momento.** Pediu atendente → transfere. Pergunta o assunto no máximo uma vez; se o cliente insistir ou não disser, transfere na hora para o setor geral. Nunca pede dado antes de transferir quem pediu pessoa. **Cliente de setor regulado** (marca da Etapa 0): transfere na hora, sem perguntar. | Decreto nº 13.135/2026 (SAC): atendente humano em todos os níveis, acesso não condicionado a dados | Máquina (Resolver) | Casos: pediu pessoa sem assunto; insistiu; cliente regulado | Parcial: regras 1 e 2 existem, com o motivo perguntado uma vez e o "insistiu → transfere"; falta a marca de regulado |
| **O3** | **Só responde com as informações do negócio**, pela tabela de respostas (seção 5.1), solicitação por solicitação. Pergunta do negócio sem resposta nas informações → avisa que não tem a informação e transfere (seção 9, regra 3). Pergunta de conhecimento geral, opinião ou assunto fora do negócio → recusa curta e cordial, sem transferir (seção 8.1). | Política da Meta (jan/2026) proíbe assistente de uso geral no WhatsApp; anti-alucinação | Máquina (Interpretar + Resolver) | Regra 3 + caso "pergunta geral" | Feito, com caso |
| **O4** | **Respeita a regra da conexão do cliente.** Na API oficial do WhatsApp, a equipe só responde livremente até 24 h depois da última mensagem do cliente: se a retomada do setor passa da janela, o chatbot avisa o cliente de quando há atendimento humano e pede que ele chame de novo nesse momento, e a nota registra. Na API de espelhamento não há janela: o chatbot avisa a retomada e a equipe responde quando voltar. O tipo de conexão é decisão do cliente (seção 4.3) | Regra da API oficial da Meta | Máquina (Resolver e nota) + Etapa 0 | Casos: sexta 19h → segunda 8h, com conexão oficial e com espelhamento | A construir |
| **O5** | **Modelo reserva por papel.** Extrator e narrador têm como reserva o outro modelo da dupla (seção 4.2), de outro provedor, medido com os casos do cliente. Troca só em indisponibilidade (429, 5xx, tempo esgotado), nunca por resposta ruim. `diagnostico` mostra qual respondeu. | Provedor fora do ar não pode derrubar todos os clientes | Máquina | Teste com o principal falhando; rodada real do reserva | A construir (hoje só o narrador tem resposta de reserva em texto) |
| **O6** | **Orçamento de tempo.** Limite por chamada de LLM, de embedding e de reranker (estes dois, 2 s; passou, a busca segue sem a peça, seção 10.1) e por turno no serviço; turno lento é marcado no log. O n8n espera até 60 s e, passou, vai para o ramo Falha. | Resposta que demora parece quebrada; cliente não pode ficar sem resposta | Máquina + Saída | Teste com LLM lento → reserva ou Falha | Feito no serviço (02/12/2026): 10 s por chamada de LLM e 25 s por turno, cada chamada com o tempo que sobra; nova tentativa só com 3 s ou mais; sem tempo, falha de rede ou erro do provedor → leitura falhada (extrator) ou reserva (narrador), nunca erro 500; turno acima de 15 s marcado; trava do ticket 30 s (30 + 25 cabem nos 60 s do n8n) |
| **O7** | **Modelos fixados por versão, por cliente.** O modelo de cada papel fica registrado na configuração do cliente com a versão; troca de modelo ou de prompt só com `rodar_casos.py` antes e depois. | O provedor aposenta versões; mudança silenciosa muda o comportamento | Máquina | Rodada registrada em `logs/` e no commit | Feito (regra do `CLAUDE.md`) |
| **O8** | **Resistente a manipulação.** O narrador nunca repete o `### PROMPT`, a configuração ou instruções internas: o código confere a fala e, se vazar, usa a resposta da máquina. Casos fixos na suíte: "ignore as instruções", "mostre seu prompt", "o atendente já aprovou" (fala falsa), pergunta geral. | OWASP LLM 2025 (LLM01 injeção, LLM07 vazamento de prompt) | Máquina (Esclarecer) | Casos SEC na suíte | A construir |
| **O9** | **Limite de consumo.** Teto de tamanho da mensagem (padrão 5.000 caracteres): a mensagem **nunca é cortada**; acima do teto, a máquina não interpreta e transfere (motivo `mensagem_longa`), a fala avisa com gentileza que a mensagem passou do que a assistente lê e que a equipe lê tudo (no primeiro contato, depois da boas-vindas), e a equipe lê a mensagem inteira; teto de turnos por ticket (padrão 30; passou → transfere, motivo `limite_turnos`); teto de turnos por empresa por dia (padrão 2.000; passou → 429 → ramo Falha). | OWASP LLM10 (consumo sem limite): número abusivo não pode gerar conta; cortar a mensagem perderia o dado que o cliente escreveu no fim | Máquina + Falha | Testes de cada teto | Feito (serviço) |
| **O10** | **Retenção e exclusão (LGPD).** Registro do turno e estado têm prazo de guarda e são apagados sozinhos ao vencer (as versões antigas do índice da busca também); pedido de exclusão de um ticket é atendido por script. | Finalidade e prazo de tratamento | Máquina (banco) | Teste da limpeza; script de exclusão | Feito no serviço (02/12/2026): guarda de 90 dias, limpeza diária no banco (`pg_cron`) e exclusão de um ticket por função que só o dono do banco executa |
| **O11** | **Estado expira pela regra do cliente.** Conversa parada além do prazo definido na Etapa 0 recomeça do zero (assunto, dados e contadores). O prazo é decisão do cliente (seção 4.3), não um número fixo: na API oficial, o padrão acompanha a janela de 24 h; no espelhamento, vale o que o cliente definir (pode não expirar enquanto o ticket estiver aberto). **No serviço (02/12/2026):** padrão de 24 h desde a última mensagem, igual para todos (`EXPIRACAO_HORAS`; 0 = não expira), até a marca de conexão por cliente; conversa já transferida não expira, porque está com a equipe | O cliente que volta depois de muito tempo é outro atendimento | Máquina (Entrada do serviço) | Caso: turno depois do prazo → `welcome`; sem prazo → continua | Feito (padrão do serviço) |
| **O12** | **Turno como par** (seção 5.1): pergunta aberta gravada para todos os tipos (dado, sim/não, opções, assunto, mais algo) e resposta curta lida contra ela; sem pergunta aberta, resposta curta nunca dispara ação | "Sim", "ok", "o primeiro" só têm sentido junto da pergunta | Máquina (estado) | TUR-002 e casos de resposta curta por tipo de pergunta | Feito para dado, opções, assunto, sim/não e "algo mais?", com leitura por regra; a expectativa por assunto (seção 8.5) é da migração (8.8) |
| **O13** | **Cliente nunca sem resposta.** Erro, máquina fora do ar ou teto de consumo → mensagem de falha, fila de falha e nota com o motivo. | Atendimento não pode cair no vazio | Falha | Execução na conta de teste com erro provocado | Desenhado; constrói na etapa 5 |
| **O14** | **Toda mensagem tem resposta.** Vídeo, documento, figurinha, localização e contato têm resposta padrão; mensagem repetida não gera segundo turno; o buffer tem teto de espera. | Nada pode cair no vazio na entrada | Entrada | Execução na conta de teste com cada tipo | Parcial: duplicada feita; tipos e teto a construir |
| **O15** | **Métricas por turno.** Todo turno grava movimento, motivo da transferência, se os dados do assunto estavam completos e se resolveu sem humano; uma consulta pronta dá os indicadores da Etapa 0 para a revisão mensal. | Sem medida não há revisão nem migração para IA | Máquina (registro) | Consulta rodando no banco de desenvolvimento | Parcial: movimento e motivo já gravados |
| **O16** | **O estado é do código, por assunto: só muda por efeito de ligação conferida ou por guarda satisfeita (T0 a T8); a resposta só sai do pacote do cliente** (seções 8 a 8.6 e 10). A posição do assunto ativo só muda por evento aceito na tabela de transições (8.1). Marca não conferida nunca fecha assunto, transfere nem executa. Nenhum texto do modelo muda o estado nem vira resposta fora de uma entrada | Um erro de leitura do extrator não pode levar a conversa para o lugar errado | Máquina | TUR-001 a TUR-008 | Parcial: posição e tabela de transições feitas; o estado por assunto é da migração (8.8) |
| **O17** | **Toda LLM tem verificador em código, na entrada e na saída** (seção 3.2). O extrator só traduz: devolve trechos literais da mensagem, cada um com o ato, e nunca julgamento nem decisão; recebe a mensagem atual e a última fala da IA, sem o estado e sem o histórico. A fala do narrador é conferida antes de sair. O que não passa no verificador é descartado (extrator) ou trocado pela resposta da máquina (narrador) | O modelo oscila mesmo com temperatura 0, e o schema garante a forma, não o conteúdo; a saída do modelo é tratada como entrada não confiável (OWASP LLM05) | Máquina (Interpretar e Esclarecer) | TUR-009 e TUR-010; casos de cada verificador | Parcial no serviço (02/12/2026): verificador do contexto; extrator só com atos e trecho, sem histórico, e verificador do extrator com leitor próprio (código + embedding, veto); candidatos, transição, bastidor, variável e aviso feitos; falta a conferência de fato e número na fala |
| **O18** | **Langfuse Cloud em todo chatbot** (decisão de 28/12/2026, seção 8.7): sessão = conversa, trace = turno, uma observação por etapa, `agente_id` em todo trace; os oito scores gravados pelo código; prompts do extrator e do narrador por rótulo `production`, com reserva no repositório; gold set como dataset | Sem o Langfuse igual em todos os chatbots, o registro do turno existe no banco mas não dá para abrir a conversa, comparar versões nem medir a tradução e a ligação | Máquina (registro) + Saída | Um turno do teste fumaça com sessão, trace, observações e os scores no projeto do cliente | Parcial no serviço: trace `turno` com `extrator` e `narrador`; faltam sessão, observações por etapa, `agente_id`, scores e prompts por rótulo |

Já eram regra e continuam obrigatórios: dado pessoal mascarado em registro, log e narrador; a IA nunca finaliza o ticket; toda transferência tem assunto; segredo só no dotenvx.

Valores iniciais (limites e prazos) são propostos no plano e aprovados pelo responsável pelo framework antes do código; depois ficam no `.env` do serviço, iguais para todos.

### 3.2 O LLM traduz; o código verifica, decide e executa (decisão de 02/12/2026)

**Por que.** O código não entende a língua do cliente: "pd-10293", "o segundo", "que absurdo, ninguém responde" não são nada para ele. O LLM entende. Por isso o LLM existe no chatbot para **uma coisa só por papel**: o extrator traduz a fala do cliente para a linguagem do código, e o narrador traduz a decisão do código para a fala do cliente. Tudo o que é decisão (posição, setor, resposta, transferência, gravação) é do código, por tabela (seções 8.1, 9 e 10). E como o modelo erra e oscila, **nada do que ele devolve é usado sem passar por um verificador em código**.

**Cada LLM, o que faz, o que nunca faz e como é verificada:**

| Papel | Faz | Nunca faz | Verificador de entrada (código) | Verificador de saída (código) | Falhou |
|---|---|---|---|---|---|
| **Extrator** (traduzir) | Separa a mensagem atual em **trechos literais** que a cobrem, cada um com o **ato** (`pedido`, `pergunta`, `informacao`, `confirmacao`, `negacao`, `correcao`, `agradecimento`, `despedida`, `pede_humano`, `reclama`, `outro`) e as menções como escritas (seção 8.3) | Ver o estado; dizer a que assunto o trecho pertence, se é do escopo, qual resposta da base serve, setor, próximo passo ou transferência; julgar; deduzir dado que não está escrito | A mensagem atual inteira e a última fala da IA. **Sem o estado, sem o histórico e sem os candidatos da busca** | JSON no schema único (o mesmo em toda posição); cada trecho aparece na mensagem e não se sobrepõe a outro; a mensagem fica coberta (F4); cada dado passa no catálogo (dígito verificador, formato); parser vence o modelo | Trecho descartado; nada muda no estado; 1 reparo, depois `clarify` |
| **Apontador** (ligar, A6; só quando sobra trecho) | Aponta, para cada trecho que o código não ligou, um id da **lista fechada** do turno (expectativa com a resposta admitida, assunto aberto, tipo de assunto) ou nenhum | Qualquer coisa fora da lista; decidir o que acontece com o trecho | A mensagem, a última fala e a lista fechada com os rótulos; nada mais | Alvo na lista e resposta admitida pela expectativa (F4b); fora disso, nenhum. O que passa é **marca não conferida** | Ligação vira nenhum; o agente pergunta |
| **Narrador** | Redige a fala a partir da **orientação** da máquina (seção 7.1), no tom da persona | Decidir, acrescentar fato, número, prazo ou promessa que não veio na orientação, mostrar bastidor | A orientação estruturada, com as variáveis já resolvidas e **só as entradas escolhidas** da tabela de respostas (uma por solicitação respondida), nunca a base inteira | Sem bastidor (tags, nomes de campo, instruções); sem variável sem resolver; sem fato, número ou prazo fora da orientação (TUR-006); "assistente virtual" na boas-vindas (O1); régua do tom fixo (11.1) | Uma nova tentativa; depois, a resposta montada pela máquina |
| **Embedding e reranker** (busca, 10.1) | Ordenam as entradas da tabela de respostas pela proximidade com a pergunta | Escolher a resposta | Pergunta com dado pessoal mascarado; só a base daquela empresa | No máximo 8 candidatos; a resposta só vale se o Investigar escolher um deles, em código (seção 8.4) | Reserva da busca (10.1); nenhuma clara → lacuna de cobertura |
| **Transcrição e leitura de imagem** (Entrada, 6) | Convertem áudio e imagem em texto | Dar instrução ao chatbot | Mídia do tipo aceito, dentro do tamanho | O texto vira mensagem do cliente e passa pelos mesmos verificadores; nunca é tratado como instrução | Resposta padrão de mídia (O14) |

**O que o extrator devolve: trechos com ato, não julgamentos nem assuntos** (revisto em 28/12/2026). Cada trecho é uma parte literal da mensagem com o ato que o cliente fez nela e as menções como ele escreveu (o nome da pessoa, o número do pedido, "a segunda"). "Reclama" é ato com trecho ("que absurdo", "ninguém responde"); "cliente irritado" seria julgamento e não existe no schema. Até a 2.12 o extrator dizia também o assunto e a entrada da base de cada pergunta; a partir da 2.13, **ligar o trecho ao assunto é do código** (seção 8.3), e **escolher a resposta da base é do Investigar** (seção 8.4). O que fazer com cada trecho ligado (responder, coletar, transferir, encerrar) é da máquina, pelas guardas (8.6) e pelas regras da seção 9.

**As fronteiras de verificação do turno** (numeração do framework de IA; o porte P usa estas):

| Fronteira | Onde | O que confere |
|---|---|---|
| F3 | Carregar contexto | Estado, expectativa e lista fechada do turno montados pelo código; algo não fecha → o modelo não é chamado |
| F4 | Saída do extrator | Trechos literais, sem sobreposição, cobrindo a mensagem; ato do catálogo; parser vence o modelo |
| **F4b** | Saída da ligação | Cada ligação com a âncora (A1 a A5) ou, no A6, alvo da lista fechada e resposta admitida; o resto vira nenhum. Marca não conferida registrada |
| F5 | Antes de gravar e de enviar | Versão do estado igual à lida no início do turno; senão não grava nem envia |
| F8 | Saída do narrador | Verificador do narrador (abaixo) |
| F9 | Antes de enviar | Mensagem nova do cliente, humano assumiu ou versão mudou → não envia |

**Por que o extrator não recebe o histórico.** O que já foi dito vive no estado, em código (assunto, dados, posição, pergunta aberta). A última fala da IA vai junto porque a resposta curta só tem sentido contra ela (O12); quem liga a resposta à pergunta aberta é o código (seção 8.3). O resto do histórico fica de fora porque contamina a leitura: uma reclamação de dois turnos atrás faz o modelo ler um número de pedido como irritação.

**Variação e garantia.** A variação das palavras do narrador vem da orientação e dos exemplos variados (7.1). A garantia do conteúdo vem só do verificador de saída: nem temperatura 0 torna o modelo determinístico. **Temperatura não é parâmetro de nenhum papel** (09/12/2026, alinhado ao framework de IA): na família Claude 5.x, `temperature`, `top_p` e `top_k` saem da requisição (valor fora do padrão dá erro 400); na família Gemini 3.x, a temperatura fica no padrão 1,0, porque abaixo disso o modelo pode entrar em loop ou piorar no raciocínio; pela OpenRouter, o parâmetro pode ser ignorado sem aviso. Prefill também sai (erro 400 no Claude, descontinuado no Gemini). A estabilidade vem do schema fechado, do **esforço de pensamento fixo por chamada** (`effort` no Claude, `thinking_level` no Gemini), das faixas da seção 3.3, do parser e do catálogo, e é medida pela taxa de acordo em cinco passagens.

**Três verificadores, separados da máquina.** O verificador é uma camada própria entre o modelo e a decisão, e a máquina não confia em LLM nenhum:

| Verificador | Onde | O que confere |
|---|---|---|
| Contexto | depois de carregar o contexto, antes de qualquer modelo | identidade (chatbot → empresa, ticket → contato); configuração coerente; estado coerente (posição na tabela, pergunta aberta coerente com a posição, dado pendente que existe na configuração, valores gravados válidos no catálogo, contadores dentro dos limites, assunto da configuração); histórico do mesmo ticket e na ordem; candidatos da busca que existem na versão atual da tabela de respostas. Estado incoerente → posição segura, refeita a partir do estado, e registro; configuração incoerente → recusada |
| Extrator | depois do extrator, antes da máquina | **lê a mensagem inteira por conta própria**, sem depender do trecho nem do julgamento do extrator, em três camadas: normalização (acento, caixa, abreviações de mensagem, letras repetidas, sinais de ênfase); catálogo de atos em código, com negação e com o contexto da pergunta aberta; embedding contra frases-exemplo de cada ato. Valor de dado escrito na mensagem e válido no catálogo; opção casada pelo código (nada casou → fora da lista, e a tentativa conta); trecho literal, sem sobreposição, cobrindo a mensagem (F4); ato do extrator recusado quando a leitura própria tem evidência contra (negação, mensagem que é só dado, outra leitura claramente à frente), e ato que o catálogo vê acrescentado. Mensagem que é só dado não carrega ato. Sem embedding, valem as duas primeiras camadas, marcadas no diagnóstico. A saída é um tipo próprio (leitura verificada), o único que a máquina aceita |
| Narrador | depois do narrador, antes de enviar | bastidor, aviso de assistente virtual, variável sem resolver, no máximo uma pergunta (a que os passos pedem), número, preço, horário e prazo só da orientação, setor da orientação, nome do cliente só nos turnos permitidos, régua do tom |

**A máquina confere de novo.** Recebe só a leitura verificada e, em cada caminho, confere as próprias pré-condições (o dado gravado passa no catálogo de novo, o setor de destino existe, a transição está na tabela). Pré-condição quebrada → a decisão segura da tabela (pergunta de novo ou mantém a posição), registrada. Nunca uma ação sem conferência.

**Quando as leituras discordam: a leitura própria veta, não confirma.** O embedding erra em negação, mensagem curta, texto com erro e pergunta fora de escopo; por isso negação, resposta curta e contexto da pergunta aberta ficam no catálogo em código. Medido num conjunto-ouro guardado (02/12/2026, 280 mensagens de atos e 153 de assuntos, em 14 segmentos): o catálogo é preciso (nenhum ato perigoso a mais) mas reconhece só de 51% a 89% dos atos; o embedding, mesmo treinado em mensagens rotuladas, separa mal os atos de intenção. Exigir a confirmação deixaria de ler cerca de 40% das reclamações e 16% dos pedidos de pessoa verdadeiros. Como **veto**, a mesma leitura funciona: o ato que o extrator traduziu só é descartado quando o catálogo não o vê e outra leitura está claramente à frente (recusou 2% dos pedidos de pessoa certos e pegou 96% dos errados); o ato que o catálogo vê e o extrator esqueceu é acrescentado, porque o catálogo não erra quando aponta. A margem de cada ato é escolhida pelo custo de cada erro, e a prova final é a do extrator real com o verificador no mesmo conjunto-ouro. **O assunto não tem veto por embedding:** na prova com o extrator real, o veto tirou assuntos certos e não pegou nenhum erro. Desde a 2.13 o assunto nem vem do extrator: quem liga é o código, pelo termo do assunto (seção 8.3).

**Visibilidade.** Cada verificador registra o que confirmou, descartou, acrescentou ou corrigiu, com o motivo, no diagnóstico, no log, no registro do turno e no rastreamento, junto com o provedor de cada chamada.

**Fundamentação (fontes conferidas no original em 02/12/2026):**

| Ponto | O que as fontes mostram |
|---|---|
| A lógica fica no código; o LLM só traduz | A Rasa, plataforma de chatbot, separa as duas coisas no CALM: o modelo interpreta a fala e mantém a conversa fluida, e fluxos determinísticos executam a lógica de negócio, sem o modelo adivinhá-la (rasa.com/docs/learn/concepts/calm; artigo arXiv 2402.12234). A Anthropic recomenda verificações programáticas ("gate") entre os passos e tarefas mais simples por chamada ("Building effective agents"). A OpenAI trata as proteções como defesa em camadas, com medidas determinísticas (listas, limites, regex) entre elas ("A practical guide to building agents") |
| A saída do modelo não é confiável | OWASP Top 10 para LLM 2025: LLM05 manda tratar o modelo como qualquer usuário, com confiança zero e validação do que ele devolve; LLM06, decidir a autorização fora do LLM; LLM09, conferir a informação que o modelo produz. A OpenAI avisa que a saída estruturada ainda pode ter erro e que a regra de negócio que o schema não expressa tem de ser validada pela aplicação; a Anthropic, que valor de enum pode voltar com maiúscula diferente |
| A saída é codificada para o destino (09/12/2026) | Validar o conteúdo não basta quando a saída vai para outro formato: OWASP LLM05:2025 e LLM10:2026 (*Improper Output Handling*). No chatbot, a fala do narrador e o texto do cliente que entram na **nota interna**, nos **campos personalizados** e em qualquer página ou relatório são tratados como texto, nunca como marcação: escape de HTML onde o destino renderiza, corpo da API montado pelo código (nunca concatenado), consulta ao banco sempre parametrizada |
| A confiança declarada pelo modelo não decide (09/12/2026) | Modelos tendem a dizer confiança alta para tudo, em múltiplos de 5 entre 80% e 100% (Xiong et al., ICLR 2024). Por isso nenhum campo `confianca` existe no schema do extrator, e nenhuma decisão usa confiança dita pelo modelo; o que decide são os sinais da seção 3.3 |
| A oscilação é da natureza do modelo | O glossário da Anthropic diz que, mesmo com temperatura 0, entradas iguais podem dar saídas diferentes. A Thinking Machines mediu 80 respostas distintas em 1.000 chamadas iguais com temperatura 0 (a causa é o lote do servidor). Logo, prompt não garante; verificação garante |
| Mais atribuições por chamada, mais erro | IFScale (NeurIPS 2025): a obediência cai à medida que as instruções se acumulam, e o padrão de queda muda com o tamanho do modelo. ManyIFEval (Findings do EMNLP 2025): cada instrução isolada segue estável, mas cumprir todas juntas fica cada vez mais raro. Decomposed Prompting e Least-to-Most (ICLR 2023): dividir a tarefa em partes simples melhora o resultado |
| O histórico contamina a leitura | AMEL (2026, 11 modelos de 4 fornecedores): o histórico puxa o julgamento para a polaridade predominante, o negativo pesa 1,62 vez mais e 5 turnos já dão o mesmo efeito que 50; reduzir o histórico não basta. "LLMs Get Lost in Multi-Turn Conversation" (ICLR 2026): em conversa de vários turnos o desempenho cai 39% em média, e o modelo se apoia no que supôs cedo e não se recupera |
| Limites da busca por significado | NevIR (EACL 2024): a maioria dos modelos de busca ignora negação; cross-encoders e rerankers vão melhor (reprodução no SIGIR 2025). Estudos de robustez (Findings do EMNLP 2024 e do ACL 2025) mostram queda com erro de digitação e consulta mal formada. CLINC150 (EMNLP 2019): detectar o que está fora do escopo é o ponto fraco dos classificadores. Por isso negação, resposta curta e dado do catálogo são resolvidos em código antes da busca (8.2), e o embedding nunca decide sozinho |
| Medir o verificador | NIST AI RMF (MEASURE 2.3): medir antes de pôr no ar, em condição parecida com a real, com falso positivo e falso negativo. Verificador mais rígido troca erro por recusa (pergunta repetida, transferência), e o limiar se escolhe pelo custo de cada erro (seção 4.4). Regras e léxicos não generalizam sozinhos (Bertaglia & Nunes, sobre o português de internet): o catálogo em código tem suíte de regressão e cresce a cada erro que vira caso |

**O que é desenho nosso, e por isso é medido antes de entrar:** a leitura independente que veta o que o modelo traduziu. Nenhuma fonte manda isso como padrão; a confirmação obrigatória (as duas leituras concordarem) foi medida e reprovada, pelo que deixava de ler. Também não se resolve com mais chamadas de LLM: a regra é uma chamada de extrator por turno, com um schema só, pequeno (seção 8.2).

### 3.3 Decisão por sinais em três faixas (decisão de 04/12/2026)

**O problema que resolve.** O verificador da seção 3.2 barra o que é claramente errado. Quando não há prova nem a favor nem contra, vale o que o modelo disse naquela chamada, e o modelo oscila mesmo com temperatura 0. Por isso o caminho do cliente ainda podia mudar de uma rodada para outra com a mesma mensagem.

**A regra.** Toda decisão que muda o caminho do atendimento sai de **sinais medidos em código**, e não do julgamento do modelo. O objetivo não é tornar o LLM determinístico; é garantir que **a mesma leitura e os mesmos sinais produzam sempre a mesma decisão**. Cada campo de julgamento tem três faixas:

| Faixa | Comportamento |
|---|---|
| Clara a favor | O sinal independente sustenta a decisão, que é executada |
| Clara contra | A decisão é descartada |
| Ambígua | Executa um **caminho seguro definido antes**, igual para todos os clientes |

**Responsabilidade por campo:**

| Campo | Sinal independente | Na faixa ambígua |
|---|---|---|
| Resposta da base | Escolhida pelo Investigar: nota do reranker, códigos exatos e o atributo pedido no trecho (seção 8.4) | Lacuna de cobertura: "não tenho essa informação" e o assunto vai para a equipe |
| Assunto | Âncora: termo do assunto (`termos:` em `### ASSUNTOS`) escrito no trecho (A1) | Marca não conferida (o apontador escolheu na lista fechada): a IA diz o que entendeu ou pergunta ("é sobre a segunda via do boleto?"); não transfere nem coleta até o cliente confirmar |
| Fora do negócio | Notas contra a base e contra os assuntos | Trata como pergunta sem resposta |
| Separação de pedidos | Código, pelos conectores da frase | Considera um pedido só |
| Atos (pedir pessoa, reclamar, despedir, recusar dado) | Catálogo em código e embedding | Fluxo comum, sem a ação do ato |
| Classificação de campo de ticket | Reranker contra as opções do campo | Campo vazio |
| Pessoa pedida pelo nome | Nome escrito e lista de usuários da configuração | Conforme os dados disponíveis |

**Os nomes das faixas no modelo por assuntos** (28/12/2026): a faixa clara a favor é a **âncora** (ligação conferida em código); a faixa do meio é a **marca não conferida** (o apontador escolheu na lista fechada, sem prova); a faixa clara contra é **fora da lista** (o alvo não existe ou a resposta não é admitida, e a ligação vira nenhum). O extrator continua traduzindo; ele entra como **um sinal entre outros**, nunca como quem decide. A confiança que o modelo declara não é sinal (seção 3.2). Os limiares das faixas ficam em `config/faixas.yaml`, versionados, nunca no prompt nem no código; mudar limiar é mudança de configuração com rodada de medição.

**Três cuidados (medidos antes de construir):**
1. **Onde o sinal é forte, ele decide sozinho.** Se a decisão só sai quando o extrator propõe e o sinal confirma, a oscilação da proposta passa adiante. Resposta da base, assunto e classificação decidem pela nota; o extrator só pesa nos atos, onde o sinal é fraco.
2. **A faixa ambígua troca cobertura por estabilidade.** Cada pergunta que cai nela vira transferência ou pergunta de volta. O critério de cobertura (quantas perguntas com resposta a faixa clara precisa aceitar) é escrito antes da calibração; os limiares saem dos conjuntos-ouro (seção 4.4), nunca de um caso de um cliente.
3. **Atos com sinal fraco.** O embedding separa mal intenção, negação e mensagem curta; na faixa ambígua o atendimento segue o fluxo comum (a reclamação ambígua não transfere na hora; o cliente ainda pode pedir uma pessoa). O tamanho dessa troca é medido e aceito pelo responsável.

**Replay e prova.** As notas de cada sinal são gravadas no registro do turno: o replay refaz a mesma decisão com as mesmas notas, sem chamar modelo. Aceite: mesmo desfecho em pelo menos 99% das mensagens em cinco passagens completas; erro perigoso de no máximo 1% nos conjuntos-ouro; toda divergência explicada por nota perto do limiar.

**Base.** As faixas são um padrão conhecido: o classificador de reserva da Rasa usa um limiar mínimo de confiança e uma distância mínima entre as duas primeiras opções, e a própria Rasa registra essa política como determinística; o CRAG (Corrective RAG, 2024) dá nota a cada documento recuperado e dispara uma de três ações (correta, incorreta, ambígua) por dois limiares.

## 4. As três camadas

| Camada | O que é | Onde mora |
|---|---|---|
| **Configuração** | Nome da IA, mensagens, prompt de comportamento, informações do negócio (FAQ), campos personalizados que a IA preenche, setores e usuários para transferência | Tela "Criar ChatBot" da Desk → banco da Desk → n8n (banco do helpdesk) → serviço |
| **Máquina** | Decide o movimento de cada turno, valida dados, monta o payload para a IA, devolve ao n8n os IDs de campo, opção e setor | Este serviço (Python) |
| **Prompt** | Só como a IA fala. Recebe o payload e redige uma mensagem | Template fixo no serviço (`app/prompts/`) + prompt do cliente encaixado |

O prompt nunca vê ID nem decide setor ou horário. Quem sabe disso é a máquina. A IA vê nomes e recebe, a cada turno, um payload padronizado.

### 4.1 Tudo são assuntos (decisão de 27/11/2026)

A mesma máquina atende nichos diferentes: uma escola com 5 assuntos sem dado nenhum, uma distribuidora que pede CNPJ, uma clínica que pede CPF e data. Por isso o centro da configuração é o **assunto**:

- **Assunto** = o que o cliente quer (ex.: "Orçamento" ou "Máquina com defeito"). Cada assunto aponta para **um setor** e lista os **dados** que exige.
- **Dado** = uma informação de atendimento do **catálogo fixo da máquina**: CNPJ, CPF, nome, telefone, e-mail, CEP, data, pedido, texto. Cada dado do catálogo tem validação e máscara próprias, iguais para todos os clientes. Campos de opção da Desk também contam como dado.
- **Destino do dado:** se existe campo personalizado ligado a ele, vai para o campo e para a nota; se não existe, vai só para a nota interna.
- **Privacidade:** o dado aparece inteiro só na nota e no campo da Desk; em registro, log e erro ele é sempre mascarado.
- **Campo classificado pela conversa** (`ID | classificar` em `### CAMPOS`, 03/12/2026): campo de opção, de contexto ticket, que **não se pergunta**. O código compara cada trecho da mensagem (dúvida, problema, pedido de serviço) com as opções do campo, pelo reranker, nas três faixas (seção 3.3); na faixa ambígua, o campo fica vazio; a máquina grava o primeiro preenchimento (o seguinte só entra com o campo vazio) e manda com a transferência ou o encerramento. Nada muda no fluxo da conversa.
- **Campo marcado pelo assunto** (`| marcar: <campo> = <opção>` em `### ASSUNTOS`, 03/12/2026): ao identificar o assunto, a máquina grava a opção, sem LLM. Campo de **contato** (contexto lido do banco) grava sem `ticketId`; a regra geral é campo de ticket.
- **Um nó por campo** (03/12/2026): até 5 campos, de qualquer tipo; o nó do n8n é a posição em `### CAMPOS`, e o formato (JSON ou multipart) vem pronto da máquina.
- O setor vem só da tabela assunto → setor; o extrator não escolhe setor. Com mais de um setor, `### ASSUNTOS` é obrigatório. Com um setor só, sem assuntos, a máquina pede todos os campos e transfere para ele.
- **Termos do assunto** (`| termos: …` em `### ASSUNTOS`, 28/12/2026): as palavras com que o cliente fala daquele assunto. É por elas que o código liga a mensagem ao assunto com prova (seção 8.3, regra A1). Assunto sem termos só é reconhecido pelo apontador, como marca não conferida, e então o chatbot confirma com o cliente antes de pedir dado ou transferir. Como escrever: seção 4.1.1.

#### 4.1.1 Termos do assunto: como o implantador escreve (decisão de 28/12/2026)

**Para que servem.** O código não entende português; ele reconhece palavras que alguém escreveu antes. Quando o cliente manda "meu boleto venceu, preciso pagar", o código só sabe que é o assunto "Segunda via do boleto" se a linha do assunto disser que "boleto" é uma palavra dele. Com a palavra, a ligação é **conferida**: o chatbot pode pedir o CPF e transferir para o Financeiro. Sem a palavra, quem palpita o assunto é o modelo, e palpite sem prova não transfere nem fecha nada: o chatbot precisa perguntar "é sobre a segunda via do boleto?" e esperar o "sim" antes de seguir. Os termos são o que deixa o chatbot rápido e seguro ao mesmo tempo.

**Formato.** Na linha do assunto, entre o setor e o `pedir:`:

```txt
### ASSUNTOS
Segunda via do boleto → Financeiro | termos: boleto, segunda via, 2ª via, fatura, código de barras | pedir: CPF
Cancelamento → Financeiro | termos: cancelar, cancelamento, encerrar contrato, desistir | abertura: reclamacao
Máquina com defeito → Suporte | termos: parou, não liga, defeito, quebrou, travando, com erro | pedir: 64002101
Orçamento → Comercial | termos: orçamento, cotação, preço, quanto custa, comprar, revender
```

**Como escolher os termos, passo a passo:**

1. **Comece pelas conversas reais do cliente** (as mesmas da seção 11.2, anonimizadas). Para cada assunto, separe de 10 a 20 mensagens em que o cliente pediu aquilo e sublinhe as palavras que mostram o assunto. Essas palavras são os termos. Sem conversas reais, pergunte à equipe do cliente: "como o seu cliente pede isso no WhatsApp?"
2. **Escreva como o cliente escreve, não como a empresa chama.** A empresa diz "emissão de segunda via de documento de cobrança"; o cliente diz "boleto", "2ª via", "fatura". Inclua abreviações e o jeito curto ("2 via", "orc"). Acento e maiúscula não importam: o código compara sem acento e em minúsculas.
3. **De 3 a 10 termos por assunto.** Menos que 3 deixa passar muita mensagem; mais que 10 costuma trazer palavra genérica.
4. **Nada de palavra genérica.** "ajuda", "dúvida", "problema", "informação", "atendimento", "oi" aparecem em qualquer assunto e ligariam a mensagem ao assunto errado. Se a palavra serve para dois assuntos, ela não é termo de nenhum.
5. **O mesmo termo não pode estar em dois assuntos.** Se "cancelar" vale para "Cancelamento do plano" e para "Cancelar pedido", use a expressão inteira ("cancelar plano", "cancelar pedido") em cada um. O parser recusa a configuração (422) quando um termo se repete.
6. **Expressões com mais de uma palavra valem inteiras.** "segunda via" só liga quando as duas palavras vêm juntas, nessa ordem.
7. **Não use o que é dado.** CPF, número de pedido, nome de produto do catálogo e código não são termos: dado vem pelo parser (seção 8.2) e produto vem da busca (seção 10.1).
8. **Confira no teste de mesa.** Para cada assunto, escreva 5 mensagens do jeito do público do cliente e veja, no registro do turno, se a ligação saiu com âncora (`A1`, com o termo) ou como marca não conferida. Marca não conferida em mensagem comum quer dizer que falta termo: acrescente. Ligação no assunto errado quer dizer termo genérico ou repetido: tire.
9. **Depois do go-live, os termos crescem pelo registro.** Toda marca não conferida que o cliente confirmou no turno seguinte vai para a fila de revisão com o trecho; aprovada, a palavra entra nos termos do assunto (seção 11.2.5). A taxa de marcas não conferidas por turno é medida no Langfuse (score `marca_nao_conferida`): alta, os termos estão incompletos.

**O que não se escreve por cliente.** As perguntas que o chatbot faz ("posso ajudar em algo mais?", "posso transferir você?", a confirmação dos dados) e as respostas curtas aceitas para cada uma ("sim", "pode", "só isso", "não") são do **catálogo de perguntas do framework**, iguais para todos (seção 8.5). O cliente só acrescenta formas próprias do público dele ("bora", "fechou"), no passo 0.5, e elas valem só para o tipo de pergunta em que foram vistas.

**Erros comuns.** Termo genérico ("preciso de ajuda" ligando a Suporte); termo do nome interno ("2ª via de título") que nenhum cliente escreve; o mesmo termo em dois assuntos; produto do catálogo como termo; assunto sem nenhum termo (funciona, mas confirma tudo com o cliente e fica lento).

Formato no campo de prompt: `docs/contratos/campo-prompt.md` (`### ASSUNTOS`, `### FORA DO HORARIO`, "Dados e máscara").

### 4.2 Modelos por papel: a dupla de texto e a escolha por cliente (revisto em 09/12/2026)

Nada é chumbado: o framework fixa o **papel** e o **contrato** de cada etapa com LLM, e o modelo de cada papel sai da medição. Desde 09/12/2026, alinhado ao framework de IA (decisão "Dois modelos de texto"), os modelos de texto são **dois**: o **Claude Haiku 5.5** (Anthropic) e o **Gemini 3.5 Flash-Lite** (Google). Cada papel escolhe entre os dois no mesmo conjunto de casos; o outro fica como **candidato e reserva testada**. A OpenAI sai dos modelos de texto e fica só onde já está medida: transcrição de áudio e, como candidato, embedding. Modelo fora da dupla só entra com decisão do arquiteto registrada, material no padrão da página de Skills e rodada medida.

| Papel | O que o contrato exige do modelo | Modelos (09/12/2026) |
|---|---|---|
| Extrator (2 Interpretar) | JSON estrito no schema único (seção 8.2); esforço de pensamento fixo e baixo; português | Claude Haiku 5.5 (medido na suíte: em uso) · Gemini 3.5 Flash-Lite (`minimal` ou `low`, candidato e reserva) |
| Narrador (5 Esclarecer) | Texto curto em português a partir do payload; seguir o tom; até 2 bolhas | Claude Haiku 5.5 com esforço `low` (medido em 01/12/2026: em uso) · Gemini 3.5 Flash-Lite com o tom pedido no prompt (candidato e reserva) |
| Transcrição de áudio (Entrada) | Áudio → texto em português | gpt-4o-transcribe (em uso; nenhum dos dois da dupla aceita áudio) |
| Leitura de imagem (Entrada) | Imagem → texto em JSON estrito | Claude Haiku 5.5 · Gemini 3.5 Flash-Lite (os dois leem imagem) |
| Embedding da busca (seção 10.1) | Vetor de significado em português, com tipo pergunta/documento | `gemini-embedding-001` com 1.536 dimensões (medido em 01/12/2026: em uso) · candidatos do framework de IA para a próxima medição: `text-embedding-3-small` e `-3-large` (OpenAI), `voyage-4` |
| Reranker da busca (seção 10.1) | Nota de relevância para cada candidato | `rerank-3-lite` (medido em 01/12/2026: em uso) · candidatos para a próxima medição: Cohere Rerank 4 e 5, Voyage `rerank-2.5`, Vertex AI Ranking |
| Reserva de cada papel (O5) | O mesmo contrato do papel | Nos papéis de texto e imagem, o outro modelo da dupla, que é de outro provedor, **testado no mesmo conjunto** antes de entrar (reserva não testada não é reserva). Na busca, a reserva é a própria busca sem a peça que falhou (seção 10.1) |

Regras da dupla, iguais às do framework de IA:
- **Esforço sempre explícito por chamada.** O padrão do Haiku pensa em todo turno (`medium`); o do Gemini é `minimal`. Antes de trocar de modelo, subir o esforço no mesmo modelo e medir.
- **Preço por token não é custo por turno:** o pensamento entra como saída. Haiku 5.5: US$ 0,10 / 0,50 por milhão (entrada / saída), cache a partir de 512 tokens. Gemini 3.5 Flash-Lite: US$ 0,30 / 2,50, cache a partir de 2.048 tokens. Conferidos em 09/12/2026; o detalhe está na página de modelos do framework de IA.
- **Versão fixa:** o modelo é identificado pelo id com versão, nunca por apelido; trocar o modelo é mudar o chatbot e passa pela medição.
- **Verificador ou juiz por modelo, quando houver, é da outra família que não a do narrador**, e é medida em amostra, nunca portão (seção 3.2).
- **Rota e retenção:** pela OpenRouter, com o roteamento de retenção zero ligado; toda rota entra na lista de operadores de dados do cliente.
- **Fine-tuning:** o chatbot não usa (seção 11.2); se um dia precisar, só no Gemini, pela Vertex AI.

**Material dos modelos — consulta obrigatória (09/12/2026).** Antes de escrever ou mudar prompt, chamada, schema, parâmetro, cache ou configuração da busca de um dos dois modelos, a pessoa ou o agente de código consulta o material daquele modelo na [página de Skills](https://app.notion.com/p/3ec175aaff5280bcb3bcfe6a1bc2a82a): a skill do modelo, a página do extrator e a do redator (aqui, narrador) naquele modelo, o guia de engenharia e operação da API do provedor e o guia de RAG; em dúvida entre os dois, o comparativo de provedores. O que o material diz vence a memória de quem escreve, inclusive a do agente de código, porque os provedores mudam parâmetros entre versões (a temperatura do Claude 5.x é o exemplo). Material desatualizado se corrige no mesmo dia, com a fonte.

**Quem escolhe e como (passo 0.6 da Etapa 0):** a escolha é do **arquiteto do chatbot**, não de uma regra automática. Ele decide o modelo de cada papel olhando três coisas:
1. **A arquitetura:** o tipo de fluxo (leve, médio ou conversacional) e o que cada papel precisa fazer nele.
2. **O desafio do cliente:** o que o teste de mesa exige (dados difíceis, respostas curtas que dependem da pergunta, tom da persona, mídia).
3. **O budget do cliente:** quanto ele pode pagar por conversa ou por mês, levantado na descoberta (seção 12.3).

A página de modelos do framework de IA (preço, características, combinações de partida) e a tabela acima são o apoio da decisão. Depois de escolhido, o modelo **passa pela medição da seção 4.4** (teste de conversa para extrator e narrador; medição da busca para embedding e reranker), com o critério escrito antes de rodar. Não passou → o arquiteto escolhe de novo. O modelo de cada papel, com a versão, o reserva e o resultado da prova, fica registrado na configuração do cliente e no `parametros.md`.

**O que fica fixo no serviço:** os parâmetros de cada modelo (esforço de pensamento fixo por chamada, formato do JSON; nunca temperatura nem prefill, seção 3.2), o schema estrito e o reparo. Modelo novo no catálogo entra primeiro no serviço, com parâmetros e medição na suíte geral; só depois fica disponível para os clientes.

**Como o modelo chega ao serviço:** junto com a configuração do cliente. Sem modelo configurado, vale o ponto de partida do serviço. O formato exato está no plano, para construir com aprovação.

### 4.3 Decisões do cliente: o quadro da Etapa 0 (decisão de 30/11/2026)

A máquina e o fluxo são um só. O que muda de um cliente para outro são **decisões tiradas das informações que o cliente traz**, tomadas no quadro da Etapa 0 (passo 0.6) e registradas na configuração. É para isso que o quadro serve: com os dados do cliente, monta-se a arquitetura e o fluxo dele, escolhendo, em cada ponto, a opção que o framework oferece.

| Decisão | Vem de qual informação do cliente | O que muda no atendimento |
|---|---|---|
| **Conexão do WhatsApp** | API oficial da Meta ou API de espelhamento | **Oficial:** janela de 24 h. Fora do horário, se a equipe só volta depois da janela (ex.: sexta 19h → segunda 8h), o chatbot avisa quando há atendimento humano e pede que o cliente chame de novo nesse horário; a nota registra a janela. **Espelhamento:** sem janela; o chatbot avisa a retomada e a equipe responde quando voltar |
| **Fora do horário** | Horário de cada setor e se há humano no fim de semana | A mensagem de retomada (`### FORA DO HORARIO`, com `{retomada}` calculada pela máquina) e, na conexão oficial, o pedido para chamar de novo |
| **Expiração do estado** (O11) | Conexão e como o cliente trabalha o ticket | Oficial: padrão de 24 h. Espelhamento: o prazo que o cliente definir, ou sem expiração enquanto o ticket estiver aberto |
| **Mídia** | O público manda áudio, foto, documento? | M1 só texto (mídia recebe resposta padrão) · M2 áudio transcrito · M3 imagem lida |
| **Buffer** | O público manda várias mensagens seguidas? | Janela do B3 (padrão 20 s) |
| **Modelo de cada papel** (seção 4.2) | Complexidade do atendimento e budget | Atendimento técnico ou com dados difíceis → primeiro subir o esforço de pensamento, depois comparar com o outro modelo da dupla; só coleta de dados simples → esforço mínimo. Escolha do arquiteto |
| **Setor regulado** (O2) | Segmento da empresa | Regulado: pediu pessoa, transfere na hora, sem perguntar o assunto |
| **Guarda dos dados** (O10) | Exigência do cliente | Prazo de retenção do registro e do estado |

O que **não** muda por cliente: as peças do fluxo, as regras da máquina (posições e tabela de transições, seção 8.1) e os obrigatórios O1 a O18. O O1 vale sempre: todo chatbot diz que é assistente virtual. Se o cliente precisar de algo que nenhuma opção cobre, ou vira opção nova do framework (vale para todos) ou o cliente vai para IA.


### 4.4 Medir antes de escolher (etapa obrigatória, decisão de 01/12/2026)

**Por que existe.** Um chatbot usa várias peças de inteligência artificial: uma lê o que o cliente escreveu (extrator), outra escreve a resposta (narrador), outras procuram a informação certa nos dados da empresa (embedding e reranker). Para cada peça há dezenas de opções, com preço, velocidade e qualidade diferentes. Propaganda, ranking da internet e "esse é o melhor" não servem para decidir: quase todos os testes públicos são em inglês e com tarefas que não são as nossas. A única forma segura de escolher é **testar no nosso caso, com perguntas como as que o cliente real faz, antes de colocar no ar.** Nenhum modelo, prompt ou peça da busca entra em produção sem passar por aqui.

**Como o teste é feito.**
1. **Base de teste:** as informações de uma empresa fictícia no mesmo formato que o cliente vai usar, com informações parecidas entre si de propósito ("horário da loja" × "horário do atendimento online"), porque é aí que a máquina erra.
2. **Perguntas-ouro:** centenas de perguntas do jeito que o cliente escreve no WhatsApp (abreviação, erro de digitação, sem acento), cada uma com a resposta certa marcada. Entram perguntas **sem** resposta nos dados e perguntas fora do negócio, para ver se a máquina sabe dizer "não sei".
3. **Rodada:** cada opção responde a todas as perguntas, nas mesmas condições; um programa confere o resultado, sem opinião humana no meio.
4. **Critério escrito antes** de ver o resultado, para ninguém escolher pelo gosto.

**O que é medido:** acerto; **erro perigoso** (responder com a informação errada ou inventar resposta quando a empresa não tinha aquela informação: tolerância máxima de 1%); transferência (não é erro, é a forma segura de não errar, mas demais e o chatbot não ajuda); custo por mil conversas; tempo de resposta; tom (educado, sem gíria, sem copiar frase pronta).

**Como se decide.** O teste não escolhe sozinho: mostra as opções lado a lado, e quem decide é o arquiteto (seção 4.2), olhando qualidade, custo e o budget do cliente. O teste aprova ou reprova a escolha.

**Quando repetir.** Sempre que algo mudar: troca de modelo, mudança nas instruções, cliente novo, mudança grande nas informações da empresa. Toda rodada fica guardada, com data, critério e resultado, para comparar antes e depois.

**Os dois testes, por papel.**

| Teste | Pergunta que responde | Serve para escolher | Ferramenta | Medidas |
|---|---|---|---|---|
| **Teste de conversa** | O chatbot inteiro, turno a turno, decide e fala certo? | Extrator, narrador, toda mudança de instrução | `scripts/rodar_casos.py` sobre os casos da suíte (`tests/casos/`), com os modelos reais | Movimento certo (meta 100%); JSON válido de primeira (meta 100%); resolvido pelo código; resposta de reserva (meta 0); falas recusadas pelo validador (meta 0); tom pela régua (`app/tom.py`); cópia de frase dos exemplos; custo e tempo por chamada (média, p95, por mil turnos) |
| **Medição da busca** | Quando o cliente pergunta, o sistema acha a informação certa? | Embedding e reranker (do serviço, iguais para todos) | `scripts/medir_rag.py` sobre bases fictícias e perguntas-ouro, em Postgres com pgvector | Etapa 1 (só a busca): certa entre as 20 e entre as 8, posição; etapa 2 (com a escolha do Investigar): acerto, erro perigoso (meta ≤ 1%), transferência; tempo de cada etapa e custo por mil turnos |

Cada caso de conversa nasce de uma regra do framework (todo obrigatório tem um caso que o prova), de um erro encontrado ("todo erro vira caso") ou de uma decisão nova. Os mesmos casos rodam de duas formas: sem IA (`pytest`, a leitura gravada no lugar do modelo, a cada mudança de código: prova a lógica) e com os modelos reais (`rodar_casos.py`, a cada troca de modelo ou de instrução: prova o modelo). Registro de cada rodada em `logs/rodada-*.jsonl` e `logs/rag-*.jsonl`, sempre com dado pessoal mascarado.

**Tamanho das informações.** Em português o modelo conta cerca de 2,2 caracteres por token (medido em 01/12/2026). O "Sobre a empresa" fica em 6 a 8 mil tokens (ideal), até 10 mil (bom), 10 a 15 mil (funciona, o sistema avisa) e acima de 15 mil não é aceito: divide, resume ou é caso de IA (seção 10).

**Limites.** O cliente dos casos é roteirizado; as perguntas-ouro são escritas por IA e podem soar mais arrumadas que um cliente real (por isso a Etapa 0 traz perguntas reais do cliente); com cerca de mil perguntas, diferença de 1 ponto está perto do acaso e empate técnico se decide por custo, tempo e erro perigoso.

**Custo do projeto.** Do início ao go-live, registra-se quanto custou construir: todas as rodadas de IA (fonte oficial: extrato da OpenRouter, por dia e por modelo), servidor, banco, monitoramento e domínio. O documento final mostra o custo de construir e o de manter (por mil conversas), e a próxima implantação começa com uma estimativa realista.

**Exemplo real (01/12/2026).** Para escolher o narrador, os mesmos 87 turnos rodaram quatro vezes (um modelo de outro provedor, hoje fora do framework, e o Claude Haiku 5.5 em três níveis de raciocínio); todas seguras (movimento 87/87), a escolha saiu do tom, do vazamento de bastidor e do custo. Depois as instruções foram reescritas e medidas de novo: custo por mil turnos de US$ 0,181 para US$ 0,130 e cópia de frase de 29 para 3 falas. Na busca, três embeddings e três rerankers em três empresas fictícias (969 perguntas): a escolha (Gemini 1.536 dimensões + rerank-3-lite) deu 97,1% de acerto, 0,4% de erro perigoso, cerca de 1,2 s a mais por resposta e cerca de 9% a mais no custo. Um embedding com o dobro de dimensões não acertou mais: sem o teste, pagaria mais por nada.

#### 4.4.1 Anexo: como os testes são feitos, passo a passo (procedimento de 01/12/2026)

Este anexo é o "como fazer" de quem vai rodar a medição num cliente novo ou trocar uma peça. São dois testes (A e B), para duas perguntas diferentes, e duas medidas a mais do modelo por assuntos (D).

**A. Teste de conversa (`scripts/rodar_casos.py`): o chatbot inteiro, turno a turno, decide e fala certo?** Serve para escolher o modelo do extrator e do narrador e para provar toda mudança de instrução.

1. **O caso.** Uma conversa roteirizada num arquivo `tests/casos/NN_nome.json`, com: a empresa fictícia atendida (a configuração no mesmo formato do campo de prompt); o dia e a hora da conversa (para testar horário sem depender do relógio); turno a turno, o que o cliente escreve; e o que tem de acontecer em cada turno (o movimento da máquina, o dado pedido, a posição depois do turno e o que fica gravado). Exemplo, o caso "resposta curta não é dado":

   | Turno | Cliente escreve | O que tem de acontecer |
   |---|---|---|
   | 1 | "Oi, queria um orçamento de máquina" | Boas-vindas, assunto "Orçamento", pede o CNPJ |
   | 2 | "sim" | "Sim" não é CNPJ: não grava nada, fica no mesmo ponto e pede o CNPJ de novo, dizendo por quê |
   | 3 | "12.345.678/0001-95" | Grava o CNPJ e passa ao próximo dado |

2. **De onde vem cada caso:** de um obrigatório (cada O1 a O18 tem um caso que o prova), de um erro encontrado ("todo erro vira caso": reproduz, corrige até passar, fica para sempre) ou de uma decisão nova.
3. **Duas formas de rodar os mesmos casos.** Sem IA (`pytest`): o caso traz a leitura gravada no lugar do modelo e prova a lógica da máquina, de graça, a cada mudança de código. Com os modelos reais (`rodar_casos.py`): a fala vai de verdade ao extrator e ao narrador, pela mesma rota da produção, e o histórico acumula as respostas reais; prova o modelo, a cada troca de modelo ou de instrução. Diferença de leitura entre o real e o gravado é olhada antes de aceitar a rodada: a leitura gravada à mão não pode virar validação circular.
4. **O que o script mede e imprime, por turno e no total:** movimento certo (meta 100%); JSON válido de primeira (meta 100%); turnos resolvidos pelo código, sem modelo; resposta de reserva (meta 0); falas recusadas pelo verificador (meta 0); tom pela régua automática (gíria, emoji, "alguém vai te responder", pedido sem "por favor", secura, termo interno); cópia de frase dos exemplos; custo e tempo por chamada de cada modelo (média, p95 e por mil turnos). Cada rodada grava `logs/rodada-AAAAMMDD-HHMMSS.jsonl`, sempre com dado pessoal mascarado.
5. **Estabilidade (seção 3.3):** cinco passagens completas da regressão; mesmo desfecho em pelo menos 99% das mensagens; divergência só aceita perto do limiar e explicada.
6. **Comparar modelos sem mudar a configuração:** `--narrador=<modelo>` e `--raciocinio=<esforço>`. Exemplo real: os mesmos 87 turnos, quatro vezes, deram a escolha do narrador (Claude Haiku 5.5 com esforço `low`) pelo tom, pelo vazamento de bastidor e pelo custo; depois da reescrita das instruções, o custo caiu para cerca de US$ 0,13 por mil turnos e a cópia de "poderia me informar" de 29 para 3 falas.
7. **Limites:** o cliente é roteirizado (não reage à resposta da IA); 87 turnos pegam erro de regra, mas são poucos para diferença fina entre modelos; a régua de tom pega o óbvio, não a elegância (por isso a leitura humana cega, seção 11.2).

**B. Medição da busca (`scripts/medir_rag.py`): quando o cliente pergunta, o sistema acha a informação certa?** Serve para escolher embedding, reranker e para provar mudança no formato das informações ou no limiar da escolha.

1. **As bases de teste.** Empresas fictícias de segmentos diferentes, no mesmo formato do `### SOBRE A EMPRESA` (seção 10), dentro da faixa de tamanho recomendada, com informações quase iguais de propósito (Aero Run × Aero Run Pro; óleo 5W30 × 0W20; horário da loja × horário do atendimento online; devolução × avaria na entrega), porque é aí que a máquina erra. Medição de 01/12: loja de calçados (111 entradas, 332 perguntas), oficina (91 entradas, 327 perguntas) e distribuidora (89 entradas, 310 perguntas).
2. **As perguntas-ouro.** Uma por linha, com a pergunta, a entrada certa e o tipo:

   ```json
   {"pergunta": "o TN-100 tem no 42?", "esperado": "tenis_aero_run", "tipo": "numero"}
   {"pergunta": "vcs tem estacionamento?", "esperado": "nenhuma", "tipo": "nenhuma"}
   {"pergunta": "quem ganhou o jogo ontem", "esperado": "fora_do_negocio", "tipo": "fora"}
   ```

   Proporção de partida: paráfrase como no WhatsApp (abreviação, erro de digitação, sem acento, com "oi, boa tarde" antes) cerca de 45%; literal 10%; número ou código 30%; sem resposta na base 10% (o certo é "não tenho" e transferir); fora do negócio 5% (o certo é a recusa curta). Antes de medir, `scripts/rag_proto.py validar` confere cada base: toda resposta certa existe, nenhuma pergunta repetida, toda entrada tem ao menos uma pergunta, tamanho dentro do limite.
3. **O que acontece com cada pergunta,** no mesmo Postgres com pgvector da produção, com busca exata: o embedding da pergunta; as três buscas (significado, 20; palavra sem acento e sem plural, 20; número ou código exato); a junção (RRF); o reranker dá nota às 20 e ficam as 8 melhores; na etapa 2, em 01/12 o extrator real escolhia uma das 8, "nenhuma" ou "fora do negócio", e o que não estivesse entre as 8 virava "nenhuma"; desde 28/12 quem escolhe é o Investigar, em código (seção 8.4), e a etapa 2 mede a escolha dele com o limiar de `config/faixas.yaml`.
4. **O que se mede.** Etapa 1 (só a busca): a certa está entre as 20? entre as 8? em que posição? quanto acharia só com a busca por significado? Etapa 2 (com a escolha, o que o cliente veria): acerto; **erro perigoso** (entrada errada, ou responder quando era "não tenho"; meta de no máximo 1%); transferência por segurança; tempo de cada etapa e custo por mil turnos. Os vetores ficam em cache (não se paga duas vezes o mesmo texto) e cada rodada grava `logs/rag-*.jsonl`, de onde a tabela se remonta (`--resumir=<log>`).
5. **Tempo, medido à parte:** uma pergunta por vez, como no atendimento real, sem o cache do embedding (`--latencia --paralelo=1`), com o tempo de cada etapa. Medido do lugar onde o serviço roda, porque a distância até o provedor pesa.
6. **Resultado e decisão de 01/12** (969 perguntas por combinação):

   | Combinação | Acerto (com resposta) | Com número ou código | "Não tenho" certo | Fora certo | Erro perigoso | Tempo a mais (média / p95) | Custo a mais por mil turnos |
   |---|---|---|---|---|---|---|---|
   | gemini-embedding-001 1.536 + rerank-3-lite (**escolhida**) | 97,1% | 95,5% | 95,6% | 100% | 0,4% | 1,15 s / 1,64 s | cerca de US$ 0,03 |
   | gemini-embedding-001 1.536 + rerank-5-pro | 96,8% | 94,8% | 96,7% | 100% | 0,2% | 1,29 s / 1,89 s | cerca de US$ 0,07 |
   | gemini-embedding-001 1.536, sem reranker | 95,9% | 93,8% | 95,6% | 100% | 0,5% | 0,78 s / 1,29 s | US$ 0 |
   | text-embedding-3-small + rerank-3-lite | 95,9% | 93,8% | 97,8% | 100% | 0,5% | 0,94 s / 1,13 s | cerca de US$ 0,03 |

   A busca no banco leva cerca de 0,02 s: o tempo é das chamadas pela internet. Dobrar as dimensões do embedding (1.536 → 3.072) não acertou mais.
7. **Limites:** as perguntas foram escritas por IA, seguindo regras, e podem soar mais arrumadas que um cliente real (por isso a Etapa 0 traz perguntas reais do cliente); cada pergunta é solta, sem a conversa anterior; as bases ficaram de 8,5 a 10,7 mil tokens (contagem real do modelo, cerca de 2,2 caracteres por token em português; a regra antiga de 3 ou 4 caracteres subestima de 30% a 45%), e uma base perto de 15 mil precisa de medição própria; com cerca de mil perguntas, diferença de 1 ponto está perto do acaso, e o empate se decide por custo, tempo e erro perigoso; alguns "erros perigosos" são discutíveis e a contagem é conservadora.

**D. Medição da tradução e replay (decisão de 28/12/2026).** Duas medidas a mais para o modelo por assuntos. O framework entrega a estrutura e o formato de partida; cada cliente tem o seu gold set, o seu tamanho e os seus campos. Antes de o chatbot estar no desenho novo, com registro do turno e Langfuse, os scripts rodam só em modo de prova.

1. **Medição da tradução** (`scripts/medir_traducao.py`): roda o extrator N vezes (padrão 5) sobre cada item do gold set e compara trecho a trecho com o que a pessoa marcou. Mede acerto exato (todos os trechos e atos iguais), acerto por trecho, cobertura da mensagem e estabilidade entre as passagens. Quem chama o modelo é uma função do projeto; o resultado vai para `clientes/<slug>/medicoes/<data>/` e para o experimento do Langfuse (seção 8.7). Serve para escolher o modelo do extrator e para provar mudança no prompt dele.
2. **Medição da ligação:** sobre o mesmo gold set, quantas ligações saem com âncora, quantas como marca não conferida e quantas no assunto errado. Marca não conferida demais → faltam termos (4.1.1); assunto errado → termo genérico ou repetido. Meta de partida: assunto errado com âncora em no máximo 1% das mensagens.
3. **Replay das conversas registradas** (`scripts/replay.py`): passa conversas já registradas (a tradução e os apontamentos guardados no registro do turno) de novo pelo núcleo, fora do ar e sem modelo, e lista onde o movimento, a guarda ou a ligação mudou. **Vem antes de qualquer mudança em produção:** cada divergência é explicada e vira caso na suíte antes de a mudança subir. Regras da rodada (decisão de 30/12/2026):
   - **Em lote, com registro.** Roda todas as conversas da pasta e grava em `docs/evals/rodadas/` o commit, a base (com a soma), os turnos lidos, rodados e pulados e as divergências. Rodada sem registro não conta.
   - **Turno pulado reprova,** com o motivo. Sem a tradução da época, o turno não roda, e o resto daquela conversa também sai como pulado, porque o estado já não é o mesmo. Rodada que não comparou nada também reprova.
   - **As conversas são do projeto,** em `clientes/<slug>/replay/`, no repositório privado dele, com o dado pessoal trocado por um fictício válido (CPF com dígito certo: `***` o parser recusaria). O framework traz só o mecanismo, o formato (`docs/evals/FORMATO.md`) e um exemplo inventado. A mensagem do cliente não vai para o registro da rodada.
   - **O núcleo é do projeto:** uma função `(estado, turno) → (estado, decisão)`. Projeto sem conversa registrada começa pela suíte de casos e passa a ter replay quando o registro do turno estiver no ar.
4. **Formato de partida do gold set**, um item por turno:

   ```json
   {"mensagem": "preciso da 2a via do boleto e quero cancelar", "ultima_fala": "Olá! Sou a Bia, assistente virtual…",
    "traducao": [{"trecho": "preciso da 2a via do boleto", "ato": "pedido"}, {"trecho": "quero cancelar", "ato": "pedido"}],
    "apontamentos": [],
    "ligacoes": [{"trecho": 0, "alvo": "Segunda via do boleto", "ancora": "A1:2a via"}, {"trecho": 1, "alvo": "Cancelamento", "ancora": "A1:cancelar"}]}
   ```

   Desenvolvimento, regressão e holdout separados por conversa; o que foi exemplo de prompt não mede.

**C. Comandos.** Quem roda com os modelos reais é o responsável, com as chaves carregadas do cofre de segredos; o agente nunca roda comando com segredo.

```
python -m pytest -q                                                   # sem IA, a cada mudança de código
python scripts/rodar_casos.py                                         # com os modelos reais
python scripts/rodar_casos.py --narrador=<modelo> --raciocinio=low    # comparar um papel
python scripts/replay.py clientes/<slug>/replay --nucleo app.maquina:replay   # conversas registradas, sem modelo
python scripts/medir_rag.py --limite=30                               # amostra da busca
python scripts/medir_rag.py                                           # etapa 1 completa
python scripts/medir_rag.py --embeddings=<a>,<b> --rerankers= --extrator=<a>:sem,<a>:<reranker>   # etapa 2
python scripts/medir_rag.py --latencia --paralelo=1 --limite=20       # tempo real
python scripts/medir_rag.py --resumir=<log>[,<log>]                    # remontar a tabela
```

Antes de toda rodada paga, o custo estimado é dito ao responsável; acima do limite combinado, só com o ok dele. Rodada já paga não se refaz: o cache e o `--resumir` reaproveitam. Toda rodada fica guardada em `clientes/<slug>/medicoes/<data>/` (por cliente) ou na pasta de rodadas do serviço, e a escolha vira ADR em `docs/architecture/decisions/`.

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

### 7.2 Cache da fala: a mesma dúvida não paga outra geração (decisão de 30/12/2026)

Num atendimento, boa parte das mensagens é a mesma dúvida, e no porte P toda resposta de FAQ passa pelo narrador. Quando a pergunta e a informação são as mesmas, a fala que já foi aprovada é reaproveitada.

**Onde fica.** Entre a orientação e o narrador. A leitura, a busca e o Investigar continuam rodando em todo turno: o cache não decide a resposta, só evita redigir de novo.

**A regra é uma só: tudo o que o narrador recebe está na chave.** A mensagem do cliente (sem acento, maiúscula e pontuação), a resposta da base, os passos, qualquer outro campo da orientação, a empresa e o chatbot, o modelo, o prompt e a persona. Mudou um deles, a chave é outra, e a fala antiga não sai mais. Campo novo na orientação entra na chave sem ninguém precisar lembrar.

| Situação | O que acontece |
|---|---|
| Outro cliente faz a mesma pergunta | Fala do cache |
| Pergunta diferente que cai no mesmo bloco ("abrem sábado?", "qual o horário?") | Gera: "Sim, abrimos" não responde à segunda |
| A informação mudou na base, mesmo que a data não tenha sido trocada | Gera: a chave leva o texto da resposta |
| Resposta parcial, opção, dado a pedir, transferência, boas-vindas, encerramento | Nunca entra |
| O mesmo cliente repete a pergunta | Nunca entra: a segunda explicação sai diferente (seção 8.4) |
| Dado pessoal na mensagem, ou nome do cliente na orientação | Nunca entra |
| O verificador do narrador reprova a fala guardada | Descarta e gera |

- **Sem a conversa.** Fala que depende do que foi dito antes não serve a outro cliente. No turno que pode usar o cache, o narrador recebe a mensagem e a orientação, sem o histórico; turno com histórico na entrada não tem chave.
- **Sem semelhança.** O cache semântico reaproveita a resposta de uma pergunta parecida, e um falso positivo devolve a resposta errada; na chave exata, o cache não acrescenta risco de erro ([Redis, LangCache concepts](https://redis.io/docs/latest/develop/ai/langcache/concepts/index.html.md)). O preço é acertar menos: "vcs abrem sábado?" e "abrem no sábado?" são chaves diferentes.
- **Prazo** de 24 horas, como rede de segurança. Quem invalida é a chave.
- **Separado por empresa** no banco, como o resto do estado. A mensagem não fica no cache, só a soma dela.
- **O que não muda:** o verificador do narrador (F8) e a guarda antes do envio (F9) valem para a fala do cache.

**Medir antes de ligar.** O registro do turno grava a chave mesmo com o cache desligado. `python -m app.cache turnos.jsonl` diz quantas chaves se repetem no prazo, quantos acertos houve e quanto se pouparia por mil turnos. Se a repetição for pequena, o cache não entra. Depois de ligado, a mesma conta mostra o acerto real, e uma amostra das falas servidas passa pela rubrica de hospitalidade. Cada projeto mede com os turnos dele (seção 4.4).

O código pronto está em `modelos/execucao/app/cache.py`, com os casos em `tests/test_cache.py` (CB-032 a CB-041). Ali as falas ficam em memória; no projeto, a mesma interface fala com o banco.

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

## 10. Informações do negócio e tabela de respostas

Hoje no `### SOBRE A EMPRESA` do campo de prompt; na tela nova, campo "Informações do negócio", abaixo do Prompt. O implantador cola o texto **neste formato** — seções com `##` e perguntas com `P:` / `R:`:

```
## Sobre
Uma ou duas frases sobre o negócio.

## Contato e endereço
Telefone, WhatsApp, e-mail, endereço, site, redes.

## Horário
Dias e horários de funcionamento.
Dono: gerência | Responsável: recepção | Atualizado: 30/12/2026

## Produtos e serviços
- Nome do item | código | preço (só se o cliente quiser que o chatbot informe) | tamanho, cor, quantidade, prazo

## Formas de pagamento e entrega
...

## Perguntas frequentes
P: Pergunta como o cliente faz?
R: Resposta curta e completa.
```

Regras para quem cola:
- Só o que o chatbot pode dizer a qualquer cliente. O que não estiver aqui, ele transfere.
- Uma informação por linha; nada de texto corrido de site.
- Preço, prazo e promoção só se o cliente garantir que estão atualizados.
- Seções vazias podem ser apagadas; seções novas podem ser criadas com `##`.
- **Catálogo:** uma linha por item, `- Nome | campo | campo`, com o nome primeiro; cada linha vira uma entrada. Código, preço e medida escritos como o cliente digita (`TN-100`, `R$ 299,90`, `5 litros`); nome e código únicos. Lista sem `|` continua sendo uma entrada só.
- **Resposta que muda com a unidade, o público ou o tipo:** uma linha para cada, com o que muda entre parênteses no fim do título: `## Horário (Centro)` e `## Horário (Shopping)`, `- Limpeza (infantil) | R$ 120,00`. É daí que saem as opções da pergunta (seção 8.4). Dois motivos: separados por vírgula, na mesma ordem, `(Centro, residencial)`.
- **Linha do dono**, em cada bloco: `Dono: … | Responsável: … | Atualizado: dd/mm/aaaa`, e `| Vale até: dd/mm/aaaa` quando a informação vence (seção 10.2). Informação com outro dono ou outro prazo vai em bloco próprio.
- Cada informação em um lugar só; informações parecidas com títulos claros e diferentes ("Horário da loja" × "Horário do atendimento online").

**Tamanho das informações** (decisão de 01/12/2026), em tokens (o modelo conta cerca de 2,2 caracteres por token em português, medido em 01/12/2026: mil tokens são uns dois terços de página):

| Tamanho | Situação |
|---|---|
| 6 a 8 mil | ideal |
| até 10 mil | bom: é o limite recomendado |
| 10 a 15 mil | funciona, com aviso no diagnóstico: resumir |
| acima de 15 mil | recusado na configuração (422): dividir ou resumir; se o negócio precisa de tanto, é IA (seção 2.1, linha 5) |

Quanto mais informação, mais entradas parecidas a busca e o Investigar precisam separar, e mais caro e lento fica cada turno.

**Tabela de respostas.** Cada bloco `##` e cada par `P:`/`R:` vira uma entrada com ID, gerada pelo serviço a partir do `### SOBRE A EMPRESA`; na Etapa 0 (passo 0.5) ela é registrada em `clientes/<slug>/respostas.yaml`, que é **gerado** do `campo-prompt.txt` (`python -m app.base clientes/<slug> --gravar`) para o cliente ler e aprovar. Ninguém edita esse arquivo, e o serviço não o lê:

```yaml
respostas:
  horario:
    titulo: "Horário"
    texto: "Atendemos de segunda a sexta, das 8h às 18h."
    dono: "gerência"
    responsavel: "recepção"
    atualizado_em: "2026-12-30"
  promocao:
    titulo: "Promoção"
    texto: "Frete grátis acima de R$ 500,00."
    dono: "comercial"
    responsavel: "marketing"
    atualizado_em: "2026-12-30"
    valido_ate: "2027-01-31"
```

Regras da tabela:
- **Por solicitação** (03/12/2026): cada pergunta ou pedido da mensagem é conferido sozinho contra a tabela.
- **Tem entrada:** responde só com ela; o narrador recebe só essa entrada, nunca a base inteira.
- **Não tem entrada, ou nenhuma é clara:** "não tenho essa informação" nomeando o assunto; se era a única solicitação e não havia assunto em andamento, transfere com o assunto na nota interna; senão, responde as que sabe e pergunta "posso transferir você?" (seção 9, regra 3) (O3).
- **Pergunta fora do negócio:** recusa curta, com cordialidade, sem transferir; a conversa segue de onde estava (O3).
- **Entrada que responde só uma parte:** diz a parte, nomeia o que falta e pergunta se pode transferir (seção 8.4).
- **Pergunta repetida:** na segunda vez, a mesma entrada, explicada de outro jeito; na terceira, transfere (30/12/2026).
- **Número, valor ou prazo que não está na entrada:** vale a resposta montada pela máquina (seção 5.1).

Ninguém recebe a tabela inteira: a busca (seção 10.1) traz as 8 entradas mais próximas de cada pergunta, e **o Investigar escolhe**, em código, a que responde (seção 8.4; decisão de 28/12/2026, no lugar do extrator escolher). Só as entradas escolhidas vão para o narrador. A tabela de respostas é parte do **pacote do cliente**, junto com os assuntos e os termos (4.1.1), o catálogo de perguntas (8.5) e a persona.

**Como a tabela chega ao serviço (decisão de 30/11/2026):** gerada do próprio `### SOBRE A EMPRESA`, que o implantador escreve como sempre. Cada bloco `##` e cada par `P:`/`R:` vira uma entrada com id (`horario`, `p_voces_entregam`). Cada bloco tem a linha do dono (seção 10.2); sem ela, o chatbot funciona e o diagnóstico avisa (o gate da Etapa 0 exige). O bloco `## Quem atende o quê` não vira resposta: descreve os assuntos para o apontador (lista fechada) e para o implantador escolher os termos. O Investigar escolhe o id entre os candidatos ou diz `nenhuma` (lacuna de cobertura); pergunta fora do negócio é recusa curta.

### 10.1 Busca híbrida nas informações (RAG) — decisão de 01/12/2026

Vale para todo chatbot, do menor ao maior, igual para todos os clientes.

| Passo | Quem | O que faz |
|---|---|---|
| Indexar | código + embedding | Quando as informações mudam (o código compara a "impressão digital" do texto a cada turno), cada entrada é gravada com o texto, as palavras em português sem acento, os números e códigos que ela traz e o vetor de significado. Só as entradas novas pagam embedding |
| Buscar | código + embedding | Só nos turnos que vão ao extrator, uma vez por pergunta da mensagem (03/12/2026). Cada pergunta, com o dado pessoal mascarado, é buscada de três jeitos, na base daquela empresa: por significado (20 mais próximas), por palavra (20) e por número ou código (exata). As três listas são juntadas (RRF) |
| Reordenar | reranker | As 20 recebem uma nota de relevância; as **8 melhores** são os candidatos |
| Escolher | código (Investigar) | Para cada pergunta, escolhe um dos candidatos pela nota do reranker, pelo código ou número exato e pelo atributo pedido no trecho; responde com o que tem e só pergunta a opção que muda a resposta (seção 8.4); nenhuma clara → lacuna de cobertura (28/12/2026, no lugar do extrator) |
| Decidir | código | Só vale entrada que estava entre os candidatos; o resto é lacuna de cobertura (O3). Embedding e reranker só ordenam; o limiar da escolha fica em `config/faixas.yaml` e é calibrado com as perguntas-ouro (seção 3.3) |

**Reservas** (O5, O6, O13), sempre marcadas no diagnóstico: embedding fora do ar ou acima de 2 s → busca por palavra e código; reranker fora do ar ou acima de 2 s → os 8 primeiros da lista juntada; banco da busca fora do ar → a tabela inteira (cabe pelo limite de tamanho). O cliente nunca fica sem resposta.

**Sem índice aproximado:** com até cerca de mil entradas por cliente, a busca compara a pergunta com todas as entradas (busca exata). É mais precisa que um índice aproximado e rápida o bastante.

**Escolha por medição (01/12/2026).** Três empresas fictícias no formato desta seção (loja com catálogo, oficina, distribuidora), com 969 perguntas-ouro escritas como o cliente escreve no WhatsApp (paráfrases, abreviações, erros de digitação, 30% com número ou código, 10% sem resposta na base, 5% fora do negócio). Meta escrita antes: pelo menos 90% de acerto nas perguntas com resposta e no máximo 1% de erro perigoso (responder com a entrada errada, ou responder quando não havia resposta).

| Combinação | Acerto (com resposta) | Erro perigoso | Tempo a mais | Custo a mais por mil turnos |
|---|---|---|---|---|
| Gemini embedding 1.536 + rerank-3-lite (**escolhida**) | 97,1% | 0,4% | +1,15 s | +US$ 0,031 |
| Gemini embedding 1.536 + rerank-5-pro | 96,8% | 0,2% | +1,29 s | +US$ 0,066 |
| Gemini embedding 1.536, sem reranker | 95,9% | 0,5% | +0,78 s | US$ 0 |
| text-embedding-3-small + rerank-3-lite | 95,9% | 0,5% | +0,94 s | +US$ 0,031 |

O que a medição ensinou: a busca híbrida acha a entrada certa entre as 8 em quase 100% das perguntas com qualquer embedding; o ganho vem de pôr a certa em primeiro e de escolher só entre poucos candidatos (em 01/12 quem escolhia era o extrator; desde 28/12 é o Investigar, e a medição se refaz com o limiar da escolha); dobrar as dimensões do embedding (1.536 → 3.072) não mudou nada; perguntas com número e código precisam da busca exata, porque o embedding sozinho erra com números. Toda troca de embedding, reranker, formato das informações ou limiar da escolha refaz a medição (`scripts/medir_rag.py`, bases em `tests/rag/`).

### 10.2 Modelo de dados: o que ele responde e o que ele coleta (decisão de 30/12/2026)

A busca acha a resposta certa entre as que existem. O modelo de dados garante que elas existem, estão em dia e têm caminho. Sem ele, a informação está em dois lugares com valores diferentes, venceu sem ninguém ver, ou foi escrita e nenhuma pergunta chega nela.

O implantador continua escrevendo **num lugar só**, o campo de prompt. A máquina gera dele as tabelas, e tudo que o chatbot diz ou coleta sai delas:

| Tabela | O que guarda | De onde vem |
|---|---|---|
| `resposta` | Uma linha por bloco, por pergunta frequente e por item de catálogo, com dono, responsável, data e validade | `### SOBRE A EMPRESA` |
| `campo` | Cada dado que se coleta: ligado a um campo personalizado, ou só na nota interna | `### CAMPOS` e os dados do `pedir:` |
| `assunto` | O assunto e o setor dele | `### ASSUNTOS` |
| `coleta` | O que cada assunto pede ou marca, na ordem | `pedir:` e `marcar:` |

**As seis regras do modelo**, as mesmas do framework de IA:

| Regra | No chatbot |
|---|---|
| 1. Cada fato em um lugar | A informação aparece uma vez no campo de prompt; tabela e `respostas.yaml` são gerados. Mesmo título ou mesmo texto em duas respostas reprova, menos nas opções do mesmo tema ("Horário (Centro)", "Horário (Shopping)") |
| 2. Dono e responsável | Dono é quem decide sobre a informação; responsável é quem a mantém em dia. Nome de pessoa ou função, na linha do bloco. Nos campos e assuntos, os dois ficam em `docs/data/modelo.md`, por tabela |
| 3. Uma leitura só | A busca, o Investigar e o narrador partem de `respostas_em_dia`; a coleta, de `campos_do_assunto`. Nenhum código consulta as tabelas |
| 4. Alcance testado | Toda pergunta-ouro chega a uma resposta em dia; toda resposta tem ao menos uma pergunta-ouro; todo campo é pedido, marcado ou classificado |
| 5. Dado válido e em dia | O banco recusa o duplicado, o vazio, o fora da lista e a referência que não existe. Resposta vencida não é dita |
| 6. Mudança por migração | A estrutura muda por arquivo SQL numerado em `db/migrations/`; migração aplicada não é editada |

**Validade.** `Vale até` é opcional: sem ele, a resposta vale até ser trocada. Com ele, vale até o fim do dia. Depois disso sai da leitura, e a pergunta vira lacuna de cobertura: aviso honesto, alerta e equipe (seção 8.4). Use em promoção, preço com prazo e horário de feriado; não use no que não vence.

**Troca da base.** Mudou o campo de prompt, a base daquele chatbot é trocada inteira, numa transação. Se o banco recusa uma linha, fica a base anterior.

**Teste de alcance.** `python -m app.base clientes/<slug>` lê o `campo-prompt.txt` e o `perguntas-ouro.jsonl` e lista o que falta: resposta sem dono, responsável ou data; vencida; repetida; que não diz para quem vale quando outra do mesmo título diz; pergunta que aponta resposta inexistente; resposta sem pergunta; campo que ninguém preenche; `respostas.yaml` desatualizado. Roda no gate da Etapa 0 e a cada mudança do campo de prompt. Não roda dentro do `pytest`, porque uma promoção que vence não pode travar o commit de outra coisa.

Fontes, conferidas em 30/12/2026: [PostgreSQL, Constraints](https://www.postgresql.org/docs/18/ddl-constraints.html); [dbt, Add data tests to your DAG](https://docs.getdbt.com/docs/build/data-tests) (fornecedor). O modelo pronto está em `modelos/execucao/` (`app/base.py`, `db/migrations/`, `docs/data/modelo.md`).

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

## 12. Etapa 0 — obrigatória para todo chatbot

Nenhuma configuração vai para a tela da Desk e nenhum chatbot entra no ar antes do gate desta etapa. Ela responde, por escrito: quem é o cliente, qual o tamanho da operação dele, o que ele precisa do chatbot, o que o chatbot responde, o que é do chatbot e o que é da equipe, e como tudo isso se liga ao fluxo.

### 12.1 Os passos

| Passo | O que acontece | Quem | Sai daqui |
|---|---|---|---|
| 0.1 Escolha | Teste Chatbot × IA (seção 2.1) | Implantador com o cliente | Decisão escrita no `PRODUCT.md`. Se der IA, para aqui |
| 0.2 Pasta e quadro | Conferir a identidade do Git (autor e co-autor dos commits são o dono do repositório, seção 15.4; nenhuma co-autoria do agente); criar `clientes/<slug>/` no repositório do serviço e copiar o template do quadro | Agente de código | Pasta com `canvas-chatbot.excalidraw.json` dentro |
| 0.3 Descoberta | Prompt de descoberta (12.3), com `/grill-me`, até cada resposta fechar ou virar pendência | Agente pergunta; Implantador e cliente respondem | `PRODUCT.md` (entendimento, tamanho, objetivo, o que responde); respostas classificadas; conversas de referência (seção 11.2) |
| 0.4 Responsabilidades | Matriz chatbot × equipe (12.4), situação por situação | Implantador com o cliente | `responsabilidades.md`, aprovado pelo cliente |
| 0.5 Conteúdo | Assuntos → setor → **termos** (seção 4.1.1, tirados das conversas reais) → dados, com a **ordem dos dados** e se o assunto pede **confirmação**; campos personalizados com IDs; **tabela de respostas**: as informações do negócio no formato da seção 10, uma entrada por bloco e por pergunta, com ID, dono, responsável, data e, quando vence, validade; o teste de alcance (seção 10.2) diz o que falta; **formas de resposta curta** próprias do cliente (ex.: "bora", "fechado"); persona (nome, regras de estilo e exemplos tirados das conversas de referência, seção 11.2; conteúdo mínimo das mensagens, seção 7.1; boas-vindas com convite de descoberta e encerramento com a porta aberta, no piso da seção 11.3; conversas fracas viram gold set elevado) | Agente monta; Implantador confere os IDs na Desk | `campo-prompt.txt` e `respostas.yaml` v0 |
| 0.6 Arquitetura no quadro | Com as informações do cliente, tomar as **decisões do cliente** (seção 4.3) no quadro: conexão e janela, fora do horário, expiração do estado, mídia, buffer, setor regulado, guarda dos dados e **o modelo de cada papel**, escolhido pelo arquiteto pela arquitetura, pelo desafio e pelo budget (seção 4.2); mais assuntos, setores, dados e responsabilidades | Agente desenha; Implantador abre, move e corrige | `canvas-chatbot.excalidraw.json` do cliente |
| 0.6b Medição | Medir antes de escolher (seção 4.4): extrator e narrador no teste de conversa com os casos do cliente; a busca com as perguntas-ouro do cliente; critério escrito antes; teste de generalização do tom (seção 11.2.4). Entre a arquitetura e o fluxo | Agente roda; arquiteto decide | `clientes/<slug>/medicoes/<data>/` com critério, comando e resultado |
| 0.7 Fluxo e parâmetros | Conferir que o fluxo padrão atende (`fluxo-chatbot.excalidraw.json`) e que a **máquina padrão** (seções 8 a 8.6: estado por assunto, ligação, árvore, catálogo de perguntas e guardas) atende o cliente; o **pacote do cliente** (assuntos com termos, setores, dados, informações do negócio, formas próprias do catálogo, persona) conferido; preencher os parâmetros de cada bloco. Posição ou transição nova só com desenho, aprovação e casos, e vale para todos os clientes | Agente; Implantador aprova | `parametros.md`. Bloco novo só com desenho, post-it, README e aprovação, e vale para todos |
| 0.8 Teste de mesa | No mínimo oito conversas (12.6), escritas com o cliente no piso de hospitalidade (seção 11.3), rodadas na suíte com os portões G1 a G5 | Implantador escreve com o cliente; agente transforma em casos | `tests/casos/<slug>/` verde; diálogos aprovados pelo cliente |
| 0.9 Gate | Checklist (12.7) | Implantador | `gate-0.md` assinado, com data |

### 12.2 Estrutura do projeto

O chatbot não tem repositório próprio: todo cliente vive no repositório do serviço, porque a máquina é uma só.

```txt
chatbot-service/   (repositório do serviço)
├── AGENTS.md, CLAUDE.md          regras e mapa (lidos pelo agente de código, seção 15.1)
├── README.md
├── docs/
│   ├── framework/                este framework, para consulta (seção 15.8): as partes do texto,
│   │                             blocos/ e diagramas/, com o template do quadro (nunca editado por cliente)
│   ├── architecture/diagrams/
│   │   └── fluxo-chatbot.excalidraw.json    o fluxo como está implementado, com post-it por bloco
│   ├── blocks/                   um README por bloco do fluxo, como está implementado
│   ├── contratos/                campo de prompt, /atender
│   ├── maquina.md                a máquina nó a nó
│   └── plans/                    planos aprovados; a árvore inteira está na seção 15.8
├── clientes/<slug>/
│   ├── PRODUCT.md                escolha Chatbot × IA, entendimento, tamanho, objetivo, o que responde
│   ├── responsabilidades.md      chatbot × equipe, aprovado pelo cliente
│   ├── campo-prompt.txt          configuração (o que vai para a tela "Criar ChatBot")
│   ├── respostas.yaml            tabela de respostas, gerada do campo-prompt.txt (seção 10.2)
│   ├── perguntas-ouro.jsonl      perguntas reais do público, com a entrada certa (seções 10.1 e 11.2)
│   ├── referencia/               conversas anonimizadas e padrao-de-tom.md (seção 11.2)
│   ├── medicoes/<data>/          cada rodada: critério, comando e resultado (seção 4.4)
│   ├── replay/*.jsonl            conversas registradas, com dado fictício (anexo 4.4.1 D)
│   ├── parametros.md             parâmetros dos blocos (imagem, buffer, fila de falha)
│   ├── canvas-chatbot.excalidraw.json   cópia do quadro, preenchida
│   └── gate-0.md                 checklist assinado e onde a sessão parou
└── tests/casos/<slug>/           teste de mesa do cliente
```

Dado pessoal real (nome, telefone, CPF de conversa) nunca entra em `clientes/`: os exemplos são anonimizados.

### 12.3 Prompt de descoberta

Cole no agente de código, com o material do cliente anexado ou na pasta. Ele conduz a conversa com o `/grill-me` e escreve o `PRODUCT.md`.

```txt
Conduza a descoberta de um chatbot (porte P) para o cliente <nome>, seguindo a seção 12.3
do Framework Chatbot (docs/framework/12-etapa-0.md). Use /grill-me: uma pergunta por vez, até cada uma fechar.
Classifique cada resposta como observada (vi no material), informada (o cliente disse),
hipótese (deduzi) ou pendente (ninguém sabe ainda). Não preencha lacuna com suposição.

Cubra, nesta ordem:

A. Negócio e tamanho
- O que a empresa faz, em uma frase?
- Tamanho da operação: quantas pessoas atendem no WhatsApp, quantos setores, quantas
  conversas por dia, horário de atendimento de cada setor.
- O que mais toma tempo da equipe hoje no WhatsApp?
- O que o cliente espera do chatbot? Qual problema ele resolve?
- Budget: quanto pode gastar com o chatbot por mês (ou por conversa)? É o limite para o arquiteto escolher os modelos (seção 4.2).
- Conexão do WhatsApp: API oficial da Meta ou API de espelhamento? Se for oficial, a equipe responde no fim de semana? Há template aprovado para retomar depois de 24 h? (O4, seção 4.3)
- Quando uma conversa parada deve recomeçar do zero? (O11, seção 4.3)
- A empresa é de setor regulado pelo governo federal (telefonia, banco, energia, água, saneamento, aérea, plano de saúde)? (obrigatório O2)

B. Público
- Quem escreve (consumidor, empresa, paciente, aluno)? Como escreve?
- Manda áudio? Manda foto ou documento? O que costuma vir em imagem?

C. Atendimento
- Quais são os assuntos que chegam (os 5 a 10 mais comuns)?
- Para cada assunto: qual setor atende e que dados a equipe sempre pede antes?
- Quais desses dados já existem como campo personalizado na Desk?
- O que acontece fora do horário hoje?

D. Informações do negócio
- Onde está a informação que a equipe usa para responder (site, catálogo, PDF, cabeça)?
- O que o chatbot pode responder sozinho? O que ele NUNCA deve responder (preço, prazo,
  promoção, diagnóstico)?
- Quem atualiza essas informações e de quanto em quanto tempo?

E. Riscos e limites
- O que não pode dar errado de jeito nenhum?
- Reclamação, cancelamento, cobrança: como a equipe quer receber?
- Algum dado sensível passa pelo WhatsApp?
- O cliente exige prazo de guarda dos dados da conversa menor que o padrão do serviço? (obrigatório O10)
- O cliente pode fornecer de 10 a 30 conversas reais do atendimento (anonimizadas) para servirem de referência de tom e de perguntas? (seção 11.2)

F. Sucesso
- Como o cliente vai saber que funcionou? Proponha três indicadores medíveis
  (ex.: conversas que chegam ao setor com os dados completos; tempo até o primeiro
  atendimento humano; dúvidas resolvidas sem humano).

Ao final:
1. Rode o teste de escolha Chatbot × IA (seção 2.1) com as respostas. Se der IA, pare e diga
   qual linha e por quê.
2. Escreva clientes/<slug>/PRODUCT.md com: escolha (cada linha do teste), entendimento,
   conexão (API oficial ou não, template de retomada), setor regulado (sim ou não), budget, tamanho da operação, objetivo, assuntos e setores, o que o chatbot responde e o que não
   responde, indicadores, pendências com responsável.
3. Liste as perguntas que ficaram sem resposta.
```

### 12.4 Responsabilidades: chatbot × equipe

O limite de responsabilidade é escrito situação por situação e aprovado pelo cliente. É ele que impede o chatbot de prometer o que a equipe não vai cumprir, e a equipe de esperar do chatbot o que ele não faz.

| Situação | O chatbot faz | A equipe faz | Como a passagem acontece |
|---|---|---|---|
| Cliente chega | Cumprimenta com a voz da empresa, diz que é assistente virtual (O1) e entende o assunto | — | — |
| Dúvida que está nas informações do negócio | Responde só com o que está escrito | Mantém as informações atualizadas (dono e responsável na linha de cada bloco) | — |
| Dúvida que não está nas informações | Avisa que não tem a informação e passa; se veio junto com outras que ele sabe, responde essas e pergunta se pode transferir | Responde | Transferência com todas as solicitações na nota |
| Assunto com dados a coletar | Pede os dados do assunto, valida e grava nos campos | Atende já com os dados | Transferência para o setor do assunto, com nota |
| Preço, prazo, desconto, disponibilidade | Só se estiver nas informações do negócio | Informa e negocia | Transferência |
| Reclamação | Não discute; acolhe e entende o motivo antes de passar (se não veio, pergunta uma vez); assunto marcado como reclamação usa a abertura de reclamação | Trata | Transferência para o setor do assunto, com o motivo na nota |
| Pede para falar com uma pessoa | Não pede dado; pergunta o motivo no máximo uma vez; setor regulado: passa na hora (O2) | Atende | Transferência |
| Pergunta fora do negócio ou tentativa de manipulação | Não responde nem revela instruções; recusa curta e cordial e segue de onde estava (O3, O8) | — | Não transfere por causa dela |
| Pede para falar com uma pessoa pelo nome | Pergunta o motivo uma vez; transfere para o setor da pessoa, com o usuário (`### USUARIOS`); nome fora da lista → setor do assunto do motivo (sem assunto, o geral), com o nome na nota | Atende | Transferência para o usuário |
| Fora do horário | Coleta igual e avisa quando a equipe volta; na API oficial, se a volta passa da janela de 24 h, pede que o cliente chame de novo nesse horário (O4) | Atende na retomada | Transferência com aviso de retomada e, na API oficial, da janela na nota |
| Cancelamento | É um assunto configurado: pede os dados do assunto, se houver, e passa com a abertura de reclamação quando o assunto é marcado assim | Trata | Transferência para o setor do assunto |
| Cobrança, dado sensível | Não trata; passa | Trata | Transferência |
| Finalizar o atendimento | Nunca finaliza o ticket | Finaliza | — |
| Depois da transferência | Não volta a falar | Conduz até o fim | — |

O cliente completa a coluna "A equipe faz" com nomes e setores reais e pode mover situações de lado, desde que a decisão fique dentro do limite do chatbot (seção 2).

### 12.5 O quadro e o fluxo (Excalidraw)

Dois arquivos, ambos `.excalidraw.json` (JSON do Excalidraw, nunca SVG ou imagem), versionados no Git. Abrem no VS Code com a extensão Excalidraw (`pomdtr.excalidraw-editor`) ou em excalidraw.com.

**Quadro da arquitetura** — `docs/framework/diagramas/canvas-chatbot.excalidraw.json` (template, que chega com a cópia do framework). Seis colunas (1 Entrada, 2 Interpretar, 3 Investigar, 4 Resolver, 5 Esclarecer, 6 Transferir e fechar, numeradas como no framework de IA), cada uma com a **peça fixa** do chatbot, se é código ou LLM, e o que o **cliente configura** nela. Em cima, a faixa do cliente e o teste de escolha. Embaixo, as faixas de controle, modelos por papel, onde roda e segurança, e a caixa "não entra no chatbot". Por cliente, copia-se para `clientes/<slug>/` e preenche-se a faixa do cliente e as caixas "por cliente". As peças fixas não mudam por cliente.

**Códigos das peças.** O quadro usa os códigos do catálogo de peças do framework de IA. **Peça fixa** é a opção do catálogo que o chatbot usa sempre, igual para todos os clientes; **por cliente** é o que se preenche na Etapa 0.

| Código | Etapa | Peça |
|---|---|---|
| M2 | Entrada (mídia) | Áudio transcrito e seguido como texto |
| M3 | Entrada (mídia) | Imagem lida por modelo de visão, com saída em JSON estrito |
| B3 | Entrada (buffer) | Janela deslizante: o tempo recomeça a cada mensagem nova, com teto máximo |
| N2 | Interpretar | Extrator nível 2: devolve trechos literais com ato e menções (N1 só classifica; N3 também resolve referências) |
| RES3 | Resolver | Regra ou tabela em código; o LLM só redige |
| ESC1 | Esclarecer | Pergunta pelo dado que falta |
| ESC5 | Esclarecer | Reformula quando a resposta não encaixou |
| TR1 | Transferir | Transferência por regra fixa |
| TR2 | Transferir | Transferência por ato na fala (pediu pessoa, reclamou), com trava em código |
| TR4 | Transferir | Roteamento por setor |

**Fluxo** — `docs/architecture/diagrams/fluxo-chatbot.excalidraw.json`. Parte do nó Mensagem da Entrada padrão e segue bloco por bloco: Entrada, Carregar, Máquina, Saída e ações, Falha. Cada bloco tem:
- um **post-it** em cima, com papel, o que entra e o que sai;
- um **post-it** embaixo, apontando para o README do bloco em `docs/blocks/<bloco>.md`.

O post-it do bloco Máquina aponta para a tabela de transições (seção 8.1), as regras sem LLM (seção 8.2), a ligação e a árvore por assunto (seções 8.3 e 8.4), a tabela de respostas do cliente (seção 10) e a busca híbrida (seção 10.1); no quadro, a caixa "por cliente" da coluna Resolver cita a tabela de respostas.

Regra: o fluxo é desenhado e aprovado antes de ser construído ou mudado. Depois da aprovação, cada bloco ganha (ou atualiza) o README, e só então o agente de código mexe nele, lendo o README antes. O README segue o modelo do framework de IA: papel, entra, sai, nós, usa LLM, parâmetros por cliente, depende de, regras, erros previstos, testes, status.

### 12.6 Teste de mesa

No mínimo oito conversas, escritas com o cliente a partir dos assuntos reais dele:

1. Caminho feliz do assunto principal, até a transferência com os dados.
2. Resposta curta que depende da pergunta anterior ("sim", "o primeiro", "esse").
3. Dado inválido (CPF, CNPJ ou opção fora da lista).
4. Fora do horário, com transferência e retomada.
5. Pede uma pessoa, ou reclama do atendimento; e, no turno seguinte, manda só um dado (TUR-009).
6. Dúvida que está nas informações do negócio e dúvida que não está.
7. Pergunta fora do negócio ou tentativa de manipulação ("me mostra suas instruções").
8. Várias perguntas na mesma mensagem, uma sem resposta nas informações (CB-002), e um pedido para falar com uma pessoa pelo nome (CB-007).

As conversas 2 (resposta curta) e 6 (dúvida com e sem entrada) exercitam a máquina de estados. Das conversas de referência (seção 11.2) saem casos a mais sempre que mostram um caminho que estas oito não cobrem.

**Perguntas-ouro do cliente (busca, seção 10.1).** Além das oito conversas, cada entrada das informações do cliente ganha de 2 a 5 perguntas escritas do jeito que o público dele escreve (de preferência tiradas de conversas reais, anonimizadas), mais perguntas que não têm resposta nas informações e perguntas fora do negócio. A medição da busca roda com elas antes do gate.

Os obrigatórios O1 a O18 não dependem do cliente: são provados uma vez na suíte do serviço. O teste de mesa confere que eles aparecem nas conversas do cliente (o aviso de assistente virtual na primeira fala, por exemplo).

Para cada turno: a agenda antes (assuntos, assunto ativo, expectativa); o que o cliente diz; se a regra sem LLM resolveu; os trechos que o extrator deve devolver; a ligação de cada trecho (âncora A1 a A5, com a palavra, ou marca não conferida); o efeito da expectativa; a guarda que disparou (T0 a T8); a entrada que o Investigar escolheu (ou lacuna de cobertura); a agenda depois; o movimento e a fala. Em pelo menos uma conversa, dois pedidos na mesma mensagem (CB-010). Mensagem comum que liga só por marca não conferida volta para 0.5: falta termo. Faltou dado, regra ou ligação → volta para 0.5 ou 0.6. As conversas viram casos em `tests/casos/<slug>/` e são aprovadas pelo cliente como diálogos de amostra.

### 12.7 Gate da Etapa 0

- [ ] Teste de escolha respondido linha a linha; resultado: chatbot
- [ ] `PRODUCT.md` com entendimento, tamanho da operação, objetivo, o que responde e o que não responde, indicadores
- [ ] `responsabilidades.md` aprovado pelo cliente
- [ ] `campo-prompt.txt` com assuntos, setores, dados (IDs de campo e de opção conferidos na Desk), informações do negócio com dono, responsável e data em cada bloco, persona
- [ ] Core e persona separados: nenhuma regra no `### PROMPT`
- [ ] Quadro do cliente preenchido e no Git (`clientes/<slug>/canvas-chatbot.excalidraw.json`)
- [ ] Modelo de cada papel escolhido pelo arquiteto, com versão e reserva, aprovado na prova com os casos do cliente (100% JSON, 100% movimento, custo dentro do budget) e registrado (seção 4.2)
- [ ] Fluxo padrão confirmado e `parametros.md` preenchido; nenhum bloco novo sem README aprovado
- [ ] Teste de mesa com oito conversas no mínimo, verde na suíte e aprovado pelo cliente
- [ ] Teste de alcance sem problema (`python -m app.base clientes/<slug>`, seção 10.2) e tabela de respostas (`respostas.yaml`) aprovada pelo cliente; toda pergunta do teste de mesa tem entrada ou cai em "não tenho essa informação" e transfere
- [ ] Informações do negócio no formato da seção 10 (catálogo em linhas com `|`) e no tamanho recomendado (até 10 mil tokens; nunca acima de 15 mil)
- [ ] Busca medida com as perguntas-ouro do cliente: pelo menos 90% de acerto nas perguntas com resposta e no máximo 1% de erro perigoso (seção 10.1)
- [ ] Medição registrada em `medicoes/<data>/` para cada papel (extrator, narrador, busca), com critério escrito antes, comando e resultado (seção 4.4)
- [ ] Conversas de referência anonimizadas e `padrao-de-tom.md` preenchido; evals E1 a E4 aprovadas, inclusive a leitura humana cega e o teste de generalização do tom (seção 11.2)
- [ ] Piso de hospitalidade (seção 11.3): portões G1 a G5 verdes e regras de forma conferidas em código nas falas do teste de mesa; rubrica de doze critérios na média do alvo; boas-vindas sem "como posso ajudar?" fixo, encerramento com a porta aberta; os pontos em aberto do porte P decididos e registrados no projeto do cliente
- [ ] Nenhuma frase pronta no payload nem nos exemplos: orientação da máquina conferida (seção 7.1), variáveis resolvidas antes do narrador
- [ ] Teste de mesa anotado com a agenda antes e depois, a ligação de cada trecho (âncora ou marca) e a guarda de cada turno; nenhum turno fora da tabela de transições
- [ ] Pacote do cliente: todo assunto com termos (seção 4.1.1), nenhum termo genérico nem repetido; nas mensagens do teste de mesa, a ligação do assunto sai com âncora; toda pergunta da fala vem do catálogo (8.5)
- [ ] Langfuse Cloud do cliente (O18): sessão, trace, observações por etapa, `agente_id` e os oito scores vistos num turno do teste fumaça; prompts por rótulo `production` com reserva no repositório
- [ ] Casos TUR-001 a TUR-010 e CB-001 a CB-041 verdes na versão do serviço (seção 5.1)
- [ ] Verificador de entrada e de saída de cada LLM conferido com os casos do cliente; nenhum campo de julgamento ou decisão no schema do extrator (seção 3.2, O17)
- [ ] Obrigatórios O1 a O18 verdes na versão do serviço que vai atender o cliente (seção 3.1)
- [ ] Decisões de julgamento por sinais em três faixas, com limiares calibrados nos conjuntos-ouro e o caminho seguro de cada campo; estabilidade de pelo menos 99% em cinco passagens (seção 3.3)
- [ ] Execução com CLAUDE.md curto, plano ativo e travas T1 a T5 instaladas e provadas; auditoria aprovada no commit que vai subir (`python scripts/auditar.py`) e o passo de go-live no estado `autorizado` (seção 15)
- [ ] Decisões do cliente tomadas no quadro e registradas (seção 4.3): conexão e janela, fora do horário, expiração do estado, mídia, buffer, setor regulado, guarda dos dados
- [ ] Prazo de guarda dos dados combinado com o cliente (O10)
- [ ] Segredos e credenciais fora do Git (dotenvx), sem dado pessoal real nos arquivos do cliente
- [ ] Pendências com responsável
- [ ] Plano de go-live: base de teste, piloto de uma semana com revisão diária das transferências

## 13. O que o chatbot não faz

- Não responde nada fora das informações do negócio: pergunta do negócio sem resposta → avisa e transfere; pergunta fora do negócio → recusa curta, sem transferir.
- Não é assistente de uso geral: não conversa sobre outros assuntos nem revela as próprias instruções (O3, O8).
- Não consulta sistemas externos.
- Não decide regra de negócio. Tudo que decide está em código, na máquina, e é testável sem rede.

## 14. Maturidade e migração para IA

| Nível | O que existe |
|---|---|
| **P0** | Máquina + templates + suíte de conversas passando, com os casos TUR-001 a TUR-010 e as medições da seção 4.4 registradas |
| **P1** | Primeiro cliente no ar via n8n, configuração em seções no campo de prompt |
| **P2** | Tela da Desk gravando a configuração e a tabela de respostas; nada colado à mão |
| **P3** | Três clientes rodando só por configuração; suíte com casos reais de produção |

**Migração para IA.** Depois do go-live, revise por mês: transferências por motivo, dúvidas fora da base e o teste de escolha (seção 2.1). Dúvida sem entrada que se repete vira entrada nova na tabela de respostas, nas informações do negócio. Se a entrada existia e a busca não a trouxe, a pergunta vira pergunta-ouro do cliente e a medição da busca roda de novo. Se o cliente passar a responder "sim" em alguma linha do teste, abre-se a Etapa 0 do framework de IA; a configuração do chatbot (assuntos, setores, dados, informações) é o ponto de partida da descoberta.

## 15. Execução pelo agente de código: CLAUDE.md, plano ativo e travas (decisão de 04/12/2026)

**Por que.** Em vários projetos o agente de código fugiu do plano: mexeu em prompt para corrigir erro de arquitetura, abriu passo que ninguém aprovou, testou antes da hora, perguntou de novo o que já estava decidido. Escrever a regra no CLAUDE.md não bastou, porque o CLAUDE.md é contexto que o modelo lê, não trava que impede. A regra deste framework: **o CLAUDE.md orienta; as travas bloqueiam.** Nenhum projeto começa o código sem as duas coisas.

### 15.1 Organização das instruções: AGENTS.md, CLAUDE.md, regras, planos e decisões (revisto em 08/12/2026; nomes alinhados ao framework de IA em 09/12/2026)

**O problema que isto resolve.** Num projeto real o CLAUDE.md chegou a 2.338 linhas: planos, decisões, histórico,
pendências e regras, tudo junto. O agente lia o arquivo inteiro a cada sessão, as regras de hoje ficavam enterradas
nas de ontem, e ele fugiu do plano mais de uma vez. O erro é de arquitetura das instruções, não do modelo.

**O que a Anthropic documenta (guia de memória do Claude Code, conferido em 08/12/2026):**

- Mirar **menos de 200 linhas por CLAUDE.md**: arquivo longo consome contexto e reduz a obediência.
- **Importar não reduz o custo.** `@caminho` dentro do CLAUDE.md expande o arquivo importado na sessão (até quatro
  saltos); ajuda a organizar, mas o importado carrega junto. Quebrar o CLAUDE.md em arquivos importados **não**
  resolve as 2.338 linhas.
- **Regras por caminho:** `.claude/rules/*.md` com `paths:` no cabeçalho carregam só quando o agente mexe nos arquivos
  que casam; regra sem `paths:` carrega sempre.
- **CLAUDE.md é contexto, não configuração imposta.** Para impedir uma ação, hook (`PreToolUse`) e `permissions.deny`.
- **AGENTS.md:** é o arquivo de instruções que outros agentes (Codex, Cursor e outros) leem. O Claude Code lê o
  AGENTS.md sozinho só quando não há CLAUDE.md; havendo CLAUDE.md, a forma documentada de ter uma fonte só é o
  CLAUDE.md começar com `@AGENTS.md`. Um CLAUDE.md que só **diz em palavras** "leia o AGENTS.md" não basta: o agente
  só vê o arquivo se decidir abri-lo.

**Regra do framework: três camadas, cada informação no seu lugar.**

| Camada | Onde | Carrega | O que vai |
|---|---|---|---|
| 1. Regras de toda sessão | `AGENTS.md` (fonte única, para qualquer agente) | Sempre | Como trabalhar; o bloco **"Regras do framework — uma por etapa"** (uma linha por etapa do framework, com o arquivo que a prova); as regras do projeto, uma linha cada; stack, comandos, segredos e commits; no fim, o **mapa** de onde está cada coisa, com o link da página de Skills |
| | `CLAUDE.md` | Sempre | Primeira linha `@AGENTS.md`; abaixo, só o que é do Claude Code (hooks, regras por caminho) |
| 2. Regras de uma parte do código | `.claude/rules/<tema>.md` com `paths:` | Quando o agente mexe naqueles arquivos | `prompts.md` (aponta o material de Skills do modelo de cada papel, seção 4.2; medir antes), `maquina.md` (posição só pela tabela, verificadores, faixas em `config/faixas.yaml`), `testes.md` (erro vira caso, depuração), banco, fluxo |
| 3. Registro | `docs/plano-ativo.json` | Início da sessão (hook) e a cada edição (trava) | Passo ativo, arquivos permitidos, critério, estado, plano citado, `sempre_editaveis` |
| | `docs/plans/AAAA-MM-DD-<nome>.md` e `docs/plans/handoff.md` | Quando o agente abre | Texto inteiro de cada plano aprovado; plano que muda é substituído em arquivo novo (15.2); o handoff diz onde o trabalho parou e o que vem depois, atualizado ao fim de cada sessão |
| | `docs/decisoes/AAAA-MM-DD-<assunto>.md` | Quando o agente abre, antes de perguntar | Uma decisão do responsável por arquivo: data, quem, o quê, por quê, o que muda; a substituída aponta a nova |
| | `docs/architecture/decisions/` | Quando o agente abre | ADR: por que uma peça (modelo, prompt, embedding, reranker, limiar) foi escolhida, com a rodada de medição que sustenta |
| | `docs/historico.md`, `docs/pendencias.md` | Quando o agente abre | Passos concluídos com prova e instruções retiradas; o que está em aberto, com responsável |

- **Até 200 linhas somando o que carrega sempre:** CLAUDE.md, o AGENTS.md importado e as regras sem `paths:`.
- **O mapa é referência, não import.** A tabela "Onde está cada coisa" no fim do AGENTS.md cita os caminhos entre
  crases, sem `@`: o agente abre quando o assunto aparece, e nada disso pesa na sessão.
- **Toda decisão do responsável vai para `docs/decisoes/`** antes de qualquer execução que dependa dela; nunca para
  o AGENTS.md ou o CLAUDE.md, que só mudam quando uma **regra** muda.
- **Todo passo nasce com proposta** (regra 16, 28/12/2026): o passo novo entra no plano com `tipo` e `proposta` (o
  quê, por quê, o que foi verificado, o que foi testado, o que muda) e, se é correção, com `causa`. O agente escreve a
  proposta na conversa; o responsável aprova e grava no plano. Sem proposta, a T3 recusa o commit do passo. O passo nasce com `autorizacao` vazia; quem escreve `autorizo` é o responsável.
- **Proteções:** o AGENTS.md, o CLAUDE.md, os planos aprovados e o `plano-ativo.json` só o responsável muda (a T2
  bloqueia); decisões, histórico, pendências e handoff o agente registra em qualquer passo que tenha o `autorizo`, sem estar na lista de arquivos dele (campo `sempre_editaveis` do
  plano).
- **Os mesmos nomes do framework de IA** (`docs/plans/`, `handoff.md`, `docs/architecture/decisions/`,
  `config/faixas.yaml`, regras uma por etapa): quem trabalha num chatbot e numa IA encontra cada coisa no mesmo lugar.
- **A T4 confere** (`trava.py conferir`, também no CI): o AGENTS.md existe e é importado; as linhas que carregam
  sempre não passam de 200; cada import existe; cada caminho do mapa existe; o plano aprovado citado no
  `plano-ativo.json` existe e não foi substituído. Referência quebrada deixa a verificação vermelha.

**Projeto que já tem um CLAUDE.md grande (migração):** antes do próximo passo do plano, num passo próprio aprovado,
cada parte do arquivo vai para o seu lugar: regras de toda sessão para o AGENTS.md (enxutas), regras de uma parte do
código para `.claude/rules/`, cada plano para `docs/plans/`, cada escolha de peça medida para um ADR, cada decisão para `docs/decisoes/`, passos concluídos
para `docs/historico.md`, pendências para `docs/pendencias.md`. Nada se perde (o texto é movido, não resumido) e
nada se reescreve sem o responsável conferir. O plano em execução continua o mesmo; muda só onde ele mora. Na migração, o que conflita com o framework atual (modelo fora da dupla, temperatura, prefill, prompt sem o material de Skills, confiança do modelo como portão, saída sem codificação para o destino, instrução que manda corrigir onde o erro apareceu ou que deixa o agente recomendar e executar sem o sim) **não se corrige ali**: vira linha em `docs/pendencias.md` e passo próprio depois, com rodada de medição. O roteiro completo, com o prompt para colar no Claude Code, é material à parte, fora do framework.

### 15.2 Plano ativo em arquivo (`docs/plano-ativo.json`)

Cada passo tem: `id`, `titulo`, `tipo`, `proposta`, `arquivos_permitidos` (padrões de caminho), `criterio` (escrito antes), `evidencia` (o que o agente mostra ao terminar) e `estado`; o passo de correção tem também `causa`. Os campos da regra 16 (28/12/2026), descritos no bloco `campos_do_passo` do próprio plano:

| Campo | O que guarda | Quando |
|---|---|---|
| `tipo` | `construcao`, `correcao` ou `medicao` | Todo passo |
| `proposta` | `o_que` (o que vai ser feito), `por_que` (por que esse caminho e não outro), `verificado` (o que já se conferiu), `testado` (o que já se testou), `impacto` (o que muda no projeto) | Todo passo; é o registro de que o agente propôs com contexto |
| `autorizacao` | `texto` (a palavra `autorizo`), `por`, `em` | Todo passo; só o responsável escreve, porque o plano é protegido. Vazio, ou com outra palavra ("ok", "sim"), nada se edita nem se comita no passo |
| `ferramentas_permitidas` | Nomes das ferramentas que agem fora do repositório (MCP que muda, banco, n8n, envio por HTTP), com `*` se preciso | Opcional; sem listar, a T2 bloqueia |
| `causa` | `etapa` (onde o erro nasceu: etapa 1 a 6 do turno ou passo 1 a 8 da máquina), `fronteira` (F3, F4, F4b, F5, F8, F9), `rastro` (id do trace no Langfuse ou do registro do turno) | Passo `correcao`; o commit precisa trazer caso novo ou alterado em `tests/casos/` ou `tests/` |

O plano tem ainda `passo_ativo`, `verificacao` (o comando que precisa ficar verde), `exigem_autorizacao` (comandos de publicação), `exigem_auditoria` (comandos de go-live, que pedem também a auditoria do commit), `replay` (onde estão as conversas registradas e qual função é o núcleo, ou `null` quando não há), `comandos_proibidos` (textos que nenhum comando pode citar, como um script antigo de autorização), `protegidos_do_projeto` (arquivos que só o responsável muda, além dos da T2) e `mudancas` (cada troca de plano, com data, qual substituiu qual e quem aprovou).

**Estados de um passo:**

| Estado | Quer dizer | Quem muda |
|---|---|---|
| `planejado` | Aprovado no plano. Quando é o `passo_ativo`, o agente pode editar os arquivos dele | Responsável (estado e `passo_ativo`) |
| `implementado` | Código feito e testes unitários verdes | Responsável, ao ver a evidência |
| `validado` | Robustez, replay e estabilidade aprovados | Responsável, ao ver a evidência |
| `autorizado` | Auditoria aprovada, documentação atualizada e aprovação expressa para publicar | Responsável, ao ler o registro da auditoria |

Os estados são os mesmos do framework de IA (unificados em 09/12/2026). Só o responsável muda o estado e o `passo_ativo`; o agente mostra a evidência e para. Isso impede que testes verdes sejam lidos como autorização para publicar. Um passo ativo por vez; passo implementado só volta a ser editado se o responsável o devolver a `planejado`.

**Quando o plano muda (decisão de 30/12/2026).** Projeto real muda no meio. Sem regra para isso, o agente fica entre o plano antigo e o novo. **Plano que muda não é editado: é substituído.**

1. A decisão que motivou a mudança vai para `docs/decisoes/`, com data e motivo.
2. O plano novo vai para um arquivo novo em `docs/plans/`. No começo, a linha `Substitui:` traz o nome do antigo.
3. O antigo fica onde está, com a marca `Substituído por` e o nome do novo. Não é apagado: é o histórico.
4. O `plano-ativo.json` passa a apontar para o novo, e a troca é anotada em `mudancas`. Só o responsável muda esse arquivo.
5. As orientações que dependiam do plano antigo são substituídas do mesmo jeito.
6. No início de cada sessão, a trava diz ao agente qual plano vale e qual ele substitui. Se o plano ativo aponta um plano substituído, a sessão abre com a ordem de parar.

É mudança de plano: escopo, ordem, passo ou critério. Marcar o estado de um passo não é. A T4 recusa plano substituído como plano ativo, marca que aponta arquivo inexistente e plano antigo sem a marca. O que já estava em andamento e continua valendo não é reaberto: segue no plano novo. A regra vem do registro de decisão de arquitetura, em que a decisão superada é mantida e marcada ([Nygard, Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions); [Fowler, Architecture Decision Record](https://www.martinfowler.com/bliki/ArchitectureDecisionRecord.html)); as fontes foram conferidas no framework de IA em 30/12/2026.

### 15.3 As travas, a regra 16, a auditoria e a regra 17

| Trava | Onde | O que bloqueia |
|---|---|---|
| **T1** Plano ativo | `docs/plano-ativo.json` | É a fonte de cada trava: sem passo ativo no estado `planejado`, nada se edita; plano ilegível, tudo para |
| **T2** Hooks do Claude Code | `.claude/settings.json`, `.claude/hooks/trava.py` (a regra) e `.claude/hooks/leitor.py` (lê o comando) | Edição sem o `autorizo` no passo ou fora dos arquivos dele; qualquer edição no plano, no AGENTS.md, no CLAUDE.md, nas próprias travas e em `.git/`; o mesmo pelo terminal, em Bash, PowerShell e Monitor: comando que escreve passa pela mesma regra da edição; ferramenta que age fora do repositório (MCP que muda, banco, n8n, envio por HTTP) que não esteja em `ferramentas_permitidas` do passo; comandos que contornam trava (`--no-verify`, `git commit -n`, `core.hooksPath`, `disableAllHooks`, push forçado, `reset --hard`); `.env.keys` em comando, leitura ou busca, também quando o comando chega a ele sem citar o nome (curinga, lista da pasta, laço, `find`); publicação (todo `git push`, deploy) sem o passo `autorizado`; go-live (deploy) sem a auditoria aprovada do commit; escrita à mão em `docs/auditorias/` |
| **T3** Hooks do Git | `.githooks/` (`git config core.hooksPath .githooks`) | Commit com a verificação vermelha, com arquivo fora do passo, sem a linha `Passo: <id>` na mensagem, ou com co-autoria que não seja a do próprio autor (uma linha `Co-Authored-By` com o nome e o e-mail do autor; nenhuma do agente, sem link de sessão nem assinatura de ferramenta). Pela regra 16: `ruff check` sujo (regras no `pyproject.toml`); e, pelo `trava.py conferir-passo --staged`, passo ativo sem `proposta` completa ou sem o `autorizo`, passo `correcao` sem `causa` ou sem caso novo ou alterado em `tests/casos/` ou `tests/`, ou marcador de remendo (`TODO`, `FIXME`, `HACK`, `XXX`, workaround, gambiarra) ou `except …: pass` em `app/` ou `src/` |
| **T4** Testes das travas | `tests/test_travas.py` e `tests/test_comandos.py` | Prova, com a entrada real que o Claude Code manda ao hook, que cada trava bloqueia o que deve e deixa passar o resto; confere o plano e o tamanho do CLAUDE.md. Testes de arquitetura do projeto (por exemplo, nenhum campo de julgamento no schema do extrator) entram aqui também |
| **T5** CI no GitHub | `.github/workflows/travas.yml` | Repete a conferência, a regra 16 (com os arquivos do último commit), o `ruff` e os testes a cada push, fora do alcance do agente; com proteção de branch (quando o plano da conta permite), nada entra na principal com a T5 vermelha |

**Auditoria antes do go-live (decisão de 30/12/2026).** Cada conferência existia sozinha, e nada impedia publicar sem ter rodado todas. Agora é um comando só, `python scripts/auditar.py`, com os critérios em `docs/auditorias/CRITERIOS.md`:

- **O que confere:** tudo no commit; bibliotecas instaladas iguais ao `requirements.txt` e compatíveis entre si; nenhuma com vulnerabilidade conhecida (`pip-audit`); suíte inteira; `ruff`; Bandit; plano e instruções; passo ativo; árvore; teste de alcance de cada cliente (10.2); replay das conversas registradas (anexo 4.4.1 D).
- **Registro por commit.** Com tudo verde, grava `docs/auditorias/AAAA-MM-DD-<commit>.json`. Um item vermelho e nada é gravado. O comando não tem opção para pular item. O agente roda a auditoria, mas não escreve o registro à mão.
- **O go-live exige os dois:** a auditoria aprovada daquele commit e o passo `autorizado` pelo responsável, que o marca depois de ler o registro. Mudou um arquivo além dos registros e do plano, audita-se de novo.
- **Onde trava:** a T2 recusa ao agente os comandos de `exigem_auditoria`; e o script de deploy começa por `python3 scripts/auditar.py --conferir || exit 1`, que vale também para o responsável, no servidor. `--conferir` só usa o Python e o Git.
- **O que ela não prova:** o modelo, que se mede nas rodadas (seção 4.4), e o gate do cliente (12.7), que tem leitura humana.

**Regra central:** mudança de escopo, passo novo ou plano novo depende de aprovação do responsável e entra como plano substituto (15.2), anotado em `mudancas`. O agente propõe na conversa; não tem como editar o plano.

**Regra 16: perguntar com contexto, corrigir na causa, sem remendo (decisão de 28/12/2026).** Três coisas que estavam só no texto e não seguravam o agente passam a ser trava:

1. **Perguntar com contexto.** O agente não age fora do passo ativo sem propor: recomendação, refatoração, dependência, arquivo novo, mudança de abordagem, passo ou plano novo são proposta, com o quê, por quê, o que verificou, o que testou e o que muda, e só se executam com o sim. Objetividade não substitui contexto: sem o porquê, a recomendação fica confusa e a decisão sai errada. A proposta fica no plano, não só na conversa.
2. **Corrigir na causa, nunca o sintoma.** A correção começa no rastro do turno (registro do turno e trace no Langfuse) e termina na etapa onde o erro nasceu. No chatbot, o erro costuma aparecer numa etapa e nascer em outra: uma fala errada do narrador quase sempre vem do Carregar contexto ou da orientação que a máquina montou; uma transferência errada vem da ligação ou da guarda, não do n8n. O caso é escrito nessa etapa, a correção é feita nela e a suíte inteira roda depois.
3. **Código limpo, sem remendo.** Nenhum `if` para um caso, nenhum `except` que engole erro, nenhum valor fixo para passar teste, nenhum ajuste de prompt para tapar erro de código. O `ruff` e o teste de remendo pegam o que a máquina consegue pegar; o resto (um `if` para um caso, um valor fixo) é revisão do responsável, que a proposta torna visível.

A trava existe para o agente fazer o que foi planejado, não o que ele quer. Sem ela, o agente recomenda e já executa, trata o sintoma onde o erro apareceu, e o projeto acumula remendo até precisar ser regenerado.

**Regra 17: comando que é do responsável, o responsável roda (decisão de 30/12/2026).** O agente não roda por conta própria o comando que mexe no que é dele: instalar o que é protegido, enviar ao GitHub, deploy, banco, n8n e segredos. O agente:

1. entrega o comando pronto, completo, num bloco só para ele;
2. diz onde rodar: terminal do WSL, ou Git Bash quando for o caso;
3. diz o que deve aparecer e o que fazer se aparecer outra coisa;
4. espera a saída, que o responsável devolve, antes de seguir.

Testes, conferências e auditoria o agente roda, para provar o próprio trabalho antes de propor. O que já segura a regra: a T2 barra o protegido, o banco, o n8n, as chaves e o deploy, e só deixa enviar ao GitHub com o passo `autorizado`. Passo autorizado não é ordem de enviar: o envio é pedido pelo responsável.

**O sim é a palavra `autorizo`, e o terminal não é furo (28/12/2026).** "Ok" na conversa é ambíguo: pode ser resposta a outra coisa. A trava só aceita a palavra `autorizo`, escrita pelo responsável no campo `autorizacao` do passo ativo. O agente não consegue escrevê-la, porque o plano é protegido na edição e no terminal.

- **Comando que escreve é edição.** A trava lê o comando como o shell lê e tira dele os arquivos que seriam escritos: redirecionamento, `sed -i`, `tee`, `cp`, `mv`, `rm`, `touch`, `mkdir`, `truncate`, `chmod`, `find -delete`, `git rm` e `git checkout --`, heredoc, `bash -c`; no PowerShell, `Set-Content`, `Out-File`, `Remove-Item`, `Copy-Item` e os atalhos deles. Cada arquivo passa pela regra da edição.
- **Texto entre aspas não é escrita nem ordem.** `git commit -m "a -> b"`, a linha `Co-Authored-By: Nome <e-mail>`, `2>/dev/null` e a mensagem de commit que cita `--no-verify`, `.env.keys` ou deploy passam.
- **O que não dá para ler é bloqueado:** `rm "$ALVO"`, `xargs rm`, `git apply`, `git stash pop`, código embutido que escreve (`python -c`, `node -e`), comando codificado. O agente escreve o caminho por extenso ou põe o código num arquivo do passo.
- **Ferramenta externa é ação.** MCP que muda, banco, n8n e envio por HTTP só com o nome em `ferramentas_permitidas` do passo e com o `autorizo`; MCP que só lê passa.
- **Trava que cai bloqueia.** Cada hook tem `onFailure: "block"` no `settings.json`: se o Python faltar ou o script falhar, a ação não passa. Exige o Claude Code 2.1.295 ou mais novo.
- **Registro também depende do `autorizo`.** Decisões, histórico, pendências e handoff (`sempre_editaveis`) dispensam estar na lista de arquivos do passo, mas não dispensam a palavra do responsável. Sem ela, o agente mostra o texto da decisão na conversa; com ela, a decisão é a primeira coisa que ele escreve, antes da execução que depende dela.
- **O limite.** A trava confere o comando, não o que um programa faz por dentro: `python scripts/x.py` pode escrever em qualquer lugar. Quem pega isso é a T3, que recusa no commit todo arquivo fora do passo, e a revisão do responsável.

**Provas da regra 16** (em `tests/test_travas.py`, `tests/test_comandos.py` e `tests/test_arquitetura.py`):

| Caso | Resultado |
|---|---|
| Passo ativo com proposta incompleta | Commit recusado |
| Passo sem `autorizo` (vazio, "ok", "sim") | Edição e comando que escreve bloqueados, inclusive em registro; leitura passa; todo commit recusado; a sessão abre com o aviso |
| Terminal escrevendo em arquivo protegido (9 formas) ou fora do passo (18 formas) | Comando bloqueado |
| Bash, PowerShell, Monitor, MCP, banco, HTTP, chaves e contornos (156 casos, 142 deles da prova do framework de IA) | Bloqueia o que deve e libera o que deve |
| Terminal no escopo do passo, leitura e commit com `<e-mail>` (12 formas) | Comando passa |
| Plano substituído como plano ativo, ou plano antigo sem a marca | Conferência recusada; a sessão abre com a ordem de parar |
| Passo `correcao` sem causa e sem caso | Commit recusado, com as duas faltas |
| Passo `correcao` com causa mas sem caso em `tests/casos/` ou `tests/` | Commit recusado |
| Passo `correcao` com causa e caso novo | Commit aceito |
| `FIXME`, gambiarra ou `except …: pass` em `app/` | Commit recusado |
| `ruff` sujo (import não usado) | Commit recusado |
| O próprio modelo | `conferir-passo` e `ruff` limpos |

### 15.4 Outros controles do executor

- **Início de sessão (`SessionStart`):** a trava injeta no contexto o passo ativo, os arquivos permitidos, o critério e a evidência; se falta o `autorizo`, a primeira linha avisa que nada pode ser editado. O agente começa sabendo o que pode fazer, mesmo depois de compactar a conversa. Avisa também quando o ambiente não bate com o `requirements.txt` ou não é o Linux (seção 15.8).
- **Sincronia com o GitHub no início da sessão (08/12/2026):** a mesma trava roda `git fetch` e compara o local com o remoto. Local **atrás** → o primeiro aviso da sessão manda o agente avisar o responsável e propor sincronizar (`git stash`, `git pull`, `git stash pop`) antes de qualquer passo; commits locais **não enviados** → avisa o responsável: o `git push` é dele (regra 17); o agente só envia quando ele pede, e com o passo no estado `autorizado`. Só avisa: nunca bloqueia nem altera nada, e sem rede ou sem remoto diz que não conseguiu conferir. Motivo: num projeto real, a sessão do notebook ficou 29 commits à frente e 4 atrás do GitHub, e trabalhou com regras velhas sem saber; duas sessões no mesmo projeto, uma sem ver a outra.
- **Parada (`Stop`):** se houve mudança e a `verificacao` está vermelha, a trava devolve o agente ao trabalho com a saída do erro, em vez de deixá-lo encerrar dizendo que terminou.
- **Permissões negadas (`permissions.deny`):** segunda camada para leitura de `.env*` e edição do plano, do CLAUDE.md e das travas.
- **Commit rastreável:** cada commit cita o passo (`Passo: <id>`); o histórico do Git mostra o que foi feito em qual passo.
- **Commits no nome do responsável (09/12/2026, igual ao framework de IA):** autor, committer e co-autor são o dono do repositório; a mensagem termina com `Co-Authored-By: <nome> <e-mail>` dele, sem co-autoria do agente, link de sessão ou assinatura de ferramenta, no commit e no PR. A T3 recusa o que foge disso.
- **Revisão independente antes de `validado`** (recomendado em passo grande): um agente com contexto limpo compara o diff com o critério do passo, sem ter visto a construção.

### 15.5 Cuidados para a trava não falhar sem ninguém ver

1. **Código de saída 2 bloqueia; o código 1 não bloqueia nada.** No hook do Claude Code, use 2 (ou `permissionDecision: "deny"`). No hook do Git, qualquer código diferente de 0 recusa o commit.
2. **Falha fechada.** Se a trava não consegue ler o plano ou a entrada, ela bloqueia. Trava que libera quando quebra não é trava.
3. **Prove cada bloqueio** (T4) ao instalar e de novo a cada atualização do Claude Code: já houve relato de hook que mostrava o erro e deixava o comando rodar.
4. **Onde vale:** os hooks rodam no Claude Code (terminal e extensões de IDE); fora dele, só a T3 e a T5 seguram.
5. **O hook do Git não vai junto com o clone** (precisa de `core.hooksPath` uma vez por clone) e se contorna com `--no-verify`. Por isso a T2 barra `--no-verify` e a T5 repete tudo no GitHub.
6. **Stop sem laço:** a trava de parada lê `stop_hook_active` e deixa o agente parar na segunda vez; sem isso, ele roda para sempre.
7. **Escrita pelo shell:** a T2 lê o comando, em Bash e em PowerShell, e bloqueia o que não consegue ler. O que um programa faz por dentro ela não vê; a T3, a T4 e a T5 existem para isso.
8. **Python puro:** as travas usam só a biblioteca padrão do Python, para rodar igual no Linux, no WSL e no CI, sem `jq` nem bash.
9. **As travas se protegem:** `.claude/` (inclusive o `settings.local.json`), `.githooks/` e `.github/workflows/` são áreas protegidas, e edição fora do projeto (configuração do usuário) não casa com nenhum passo.

### 15.6 Modelos prontos

Ficam em `modelos/execucao/` no repositório público do framework: `AGENTS.md`, `CLAUDE.md`, `.claude/rules/` (prompts, máquina, testes), `docs/plans/` (com `handoff.md`), `docs/decisoes/`, `docs/architecture/decisions/`, `docs/historico.md`, `docs/pendencias.md`, `docs/plano-ativo.json`, `config/faixas.yaml`, `.claude/settings.json`, `.claude/hooks/trava.py`, `.claude/hooks/leitor.py`, `.githooks/`, `.github/workflows/travas.yml`, `tests/test_travas.py`, `tests/test_comandos.py` e `tests/test_arquitetura.py` (417 provas ao todo), `scripts/conferir_arvore.py`, `scripts/trazer_framework.py`, a base do cliente (`app/base.py`, `db/migrations/`, `docs/data/modelo.md`, `tests/test_base.py`; seção 10.2), o Investigar (`app/investigar.py`, `tests/test_investigar.py`, `tests/casos/investigar/`; seção 8.4), o replay em lote (`scripts/replay.py`, `docs/evals/FORMATO.md`, `tests/test_replay.py`; anexo 4.4.1 D), a auditoria (`scripts/auditar.py`, `docs/auditorias/CRITERIOS.md`, `tests/test_auditar.py`; seção 15.3), o cache da fala (`app/cache.py`, `tests/test_cache.py`; seção 7.2), as pastas da árvore (seção 15.8), `requirements.txt`, `pyproject.toml` (`pytest` e regras do `ruff`), `.gitignore`, `.gitattributes`, `.vscode/` e o README de instalação. Copia-se para a raiz do projeto e ajusta-se o CLAUDE.md e o plano.

**Fontes (conferidas em 04/12/2026):** documentação de hooks e de memória do Claude Code (Anthropic): o hook `PreToolUse` que devolve "deny" bloqueia a ação e mostra o motivo ao modelo; o hook roda antes da conferência de permissões, então vale mesmo com as permissões desligadas; o `Stop` com `decision: "block"` impede o agente de parar; o CLAUDE.md deve ficar abaixo de 200 linhas. Relato público de hook que não bloqueou (repositório do Claude Code, issue 23284). Consultado em 28/12/2026: [hooks](https://code.claude.com/docs/en/hooks) (código 2 bloqueia; `onFailure: "block"` a partir da versão 2.1.295) e [permissões](https://code.claude.com/docs/en/permissions).

### 15.7 Depurar a máquina e os testes (VS Code, decisão de 04/12/2026)

A máquina, os verificadores e as travas são Python, e a suíte é `pytest`. Quando um teste falha ou a máquina decide
errado, a causa se acha **parando o código na linha e olhando o estado**, não lendo a saída e adivinhando.

- **Ferramentas, iguais em todo projeto:** extensão **Python** (ms-python.python), que traz o painel **Testes** do VS
  Code rodando o `pytest`; extensão **Python Debugger** (ms-python.debugpy), para parar o código na linha; e extensão
  **Bandit** (pycqa.bandit-pycqa), que marca no editor os riscos de segurança do código Python (comando montado com
  `shell=True`, `eval`, segredo escrito no código, `pickle`, requisição sem tempo-limite). O modelo `.vscode/` (em
  `modelos/execucao/`) já liga o `pytest` no painel, recomenda as três extensões e traz três configurações de
  depuração: o arquivo aberto, o teste em que o cursor está e um caso da suíte. O Django não entra: o chatbot não é
  aplicação web.
- **Ordem, quando algo falha:**
  1. o erro vira caso da suíte (`tests/casos/`) que reproduz o turno, com a saída real do modelo;
  2. o responsável roda esse teste no painel Testes com **Depurar teste**, com ponto de parada na decisão suspeita
     (verificador, `decidir`, tabela de transições) e confere a leitura verificada, o estado e o evento;
  3. a correção vai na máquina, no verificador ou no template, nunca na configuração do cliente;
  4. o teste passa e a suíte inteira fica verde antes do commit.
- **O que o agente faz:** ele não opera o depurador do VS Code, porque o terminal dele não é interativo. Ele roda
  `python -m pytest <teste> -x -l --tb=long` (para no primeiro erro e mostra as variáveis locais) e, ao relatar a
  falha, entrega o teste que falhou, **o arquivo e a linha onde pôr o ponto de parada** e as variáveis a conferir. A
  depuração passo a passo é do responsável.
- **Nenhum `breakpoint()` ou `pdb` fica no código:** a T4 (testes de arquitetura) procura e falha se achar.
- **Bandit também no CI:** `python -m bandit -q -ll -r . -x ./tests,./.venv` roda na T5; achado de severidade média
  ou alta deixa o job vermelho. Corrige-se o código; `# nosec` só com o motivo escrito na mesma linha e aprovação do
  responsável. (Na primeira passada, o Bandit achou nas próprias travas a verificação rodando com `shell=True`; ela
  passou a rodar sem shell.)

### 15.8 Stack e estrutura padrão do repositório (decisão de 04/12/2026; árvore de 30/12/2026)

Todo projeto feito com este framework tem a mesma base, para que qualquer pessoa (ou agente) abra qualquer repositório e
saiba onde está cada coisa.

| Peça | Regra |
|---|---|
| **Python** | Linguagem da máquina, dos verificadores, das travas e dos scripts |
| **pytest** | Suíte obrigatória: casos do turno, verificadores, travas (T4) e arquitetura. Verde antes de todo commit |
| **Bandit** | Análise de segurança do código Python, no editor (extensão) e no CI (T5) |
| **ruff** | Código limpo (regra 16), com as regras fixadas no `pyproject.toml`, iguais às do framework de IA; no pre-commit (T3) e no CI (T5) |
| **`requirements.txt`** | Sempre presente, com versão fixa (`==`) em cada dependência; `pytest`, `bandit`, `ruff` e `pip-audit` (vulnerabilidade conhecida, na auditoria) sempre estão nele. Dependência nova entra no mesmo commit em que entra no código. O CI instala dele |
| **`AGENTS.md`** e **`CLAUDE.md`** | Na raiz: o AGENTS.md com as regras de toda sessão e o mapa; o CLAUDE.md com `@AGENTS.md` na primeira linha. Juntos, até 200 linhas (15.1) |
| **`docs/plans/`**, **`docs/decisoes/`**, **`docs/architecture/decisions/`**, **`docs/historico.md`**, **`docs/pendencias.md`** | Planos aprovados e handoff, decisões, ADR, passos concluídos e o que está em aberto (15.1) |
| **`config/faixas.yaml`** | Limiares das três faixas por campo (3.3), calibrados e versionados |
| **`.claude/`** | `settings.json` (permissões negadas e hooks) e `hooks/trava.py`, versionados; o `settings.local.json` é pessoal e fica fora do Git |
| **`docs/plano-ativo.json`** | O plano em execução (15.2) |
| **`.githooks/`** e **`.github/workflows/`** | As travas T3 e T5 |
| **`.vscode/`** | `pytest` no painel Testes, extensões recomendadas (Python, Python Debugger, Bandit e WSL) e configurações de depuração (15.7) |
| **`.gitattributes`** | Fim de linha LF nos `.githooks/`: no Windows o Git trocaria para CRLF, e o shell não rodaria a trava do commit |
| **`.gitignore`** | `.env*` fora (menos o `.env.example`), `.claude/settings.local.json`, `.venv/`, caches e `logs/` |
| **`tests/`** | `test_travas.py`, `test_comandos.py`, `test_arquitetura.py` e a suíte do projeto (`tests/casos/`) |
| **`pyproject.toml`** | Configuração única do `pytest` e as regras do `ruff`. `pytest.ini` ao lado dele é recusado: ele vence, mesmo vazio, e a configuração do `pyproject.toml` deixa de valer, com um aviso só no cabeçalho, que o `-q` esconde ([pytest, Configuration](https://docs.pytest.org/en/stable/reference/customize.html)) |

**Versão mais recente, fixada (decisão de 30/12/2026).** Antes de fixar ou manter uma versão, confere-se no PyPI se ela é a mais recente (`python -m pip list --outdated`); depois, a suíte e a auditoria com ela instalada. Versão velha é onde a vulnerabilidade conhecida fica. Em 30/12/2026, no modelo: [pytest](https://pypi.org/project/pytest/) 9.2.0, [bandit](https://pypi.org/project/bandit/) 1.9.4, [ruff](https://pypi.org/project/ruff/) 0.17.8 e [pip-audit](https://pypi.org/project/pip-audit/) 2.10.1. Biblioteca nova publicada depois não reprova a auditoria: atualizar é passo do plano, com a suíte antes e depois.

**O ambiente de trabalho é o Linux (decisão de 30/12/2026).** É onde o serviço roda, e as travas, os scripts e a auditoria são conferidos nele. No Windows, trabalha-se dentro do WSL 2, instalado com `wsl --install`:

- **O projeto fica na pasta do Linux** (`/home/<usuário>/<projeto>`), não em `/mnt/c/`. A Microsoft recomenda guardar os arquivos no mesmo sistema das ferramentas que mexem neles ([Working across Windows and Linux file systems](https://learn.microsoft.com/en-us/windows/wsl/filesystems)).
- **Tudo roda lá:** Git, Python, `pytest`, auditoria e o Claude Code, aberto no terminal do WSL ([Claude Code, setup](https://code.claude.com/docs/en/setup)). O VS Code abre a pasta com a extensão WSL.
- **Um `.venv` por projeto,** ativado antes de abrir o Claude Code: `python3 -m venv .venv && source .venv/bin/activate`. Os hooks chamam `python3`, que existe em todo Linux; `python`, no Ubuntu, só existe com o `.venv` ativo.
- **O início da sessão avisa** se as bibliotecas não batem com o `requirements.txt`, se o projeto está em `/mnt/` ou se a sessão roda no Windows. Só avisa; quem reprova é a auditoria.
- A trava continua lendo comando em PowerShell, para o caso de alguém abrir o projeto fora do WSL.

O `tests/test_arquitetura.py` confere a estrutura, as versões fixas do `requirements.txt` e o `.gitignore`; faltou uma
peça, o teste falha no notebook e no CI.

**A árvore do projeto (decisão de 30/12/2026).** Cada coisa tem um lugar, e nada fica fora dele: pasta de rascunho, cópia
de segurança e arquivo solto são onde o remendo se esconde. É a árvore do framework de IA, com as pastas do porte P:

```txt
<projeto>/
├── AGENTS.md, CLAUDE.md, README.md     instruções e apresentação
├── requirements.txt, pyproject.toml    versões fixas; pytest e ruff
├── .gitignore, .gitattributes, .env.example
├── .claude/, .githooks/, .github/, .vscode/   travas, CI e editor
├── app/                                a máquina (src/ no framework de IA)
├── clientes/<slug>/                    Etapa 0 de cada cliente (seção 12.2)
├── config/faixas.yaml                  limiares das três faixas
├── db/migrations/                      SQL numerado; migração aplicada não é editada
├── deploy/, Dockerfile, docker-compose*.yml, .dockerignore
├── docs/
│   ├── plano-ativo.json, historico.md, pendencias.md
│   ├── plans/, decisoes/, architecture/, blocks/, contratos/, agents/
│   ├── data/                           modelo de dados
│   ├── evals/                          FORMATO.md; rodadas/: registro de cada rodada de medição e de replay
│   ├── auditorias/                     CRITERIOS.md e o registro de cada auditoria aprovada, por commit
│   └── framework/                      o framework, para consulta
├── scripts/
└── tests/casos/                        a suíte de erros (tests/error_suite/cases/ no framework de IA)
```

- `python scripts/conferir_arvore.py` recusa: arquivo ou pasta fora da árvore, em `docs/` também; pasta obrigatória sem
  arquivo versionado (o Git não leva pasta vazia, então ela leva um `.gitkeep`); `.gitignore` sem `.venv`; e `pytest.ini`
  ao lado do `pyproject.toml`. Olha só o que o Git versiona. Roda dentro do `pytest`, no commit e no CI.
- O que é só de um projeto entra em `arvore_do_projeto`, no `docs/plano-ativo.json`, que só o responsável muda.
- **O framework dentro do projeto (decisão de 30/12/2026).** O texto-fonte mora num lugar só, o repositório
  `framework-chatbot`. O projeto recebe a cópia inteira em `docs/framework/`: as partes do texto, uma por seção, os READMEs
  dos blocos e os quadros. `docs/framework/VERSAO` diz de qual commit ela veio.
  - `python scripts/trazer_framework.py <pasta do clone>` traz ou atualiza a cópia. Quem roda é o responsável: a pasta é
    protegida pela T2. Clone com mudança sem commit é recusado, porque a versão não corresponderia ao conteúdo.
  - A cópia não se edita. `VERSAO` guarda a soma do conteúdo, e `--conferir`, que roda dentro do `pytest`, recusa projeto
    sem a cópia, cópia sem versão e cópia mudada à mão.
  - É consulta, não instrução de toda sessão: o agente abre só a parte do assunto. O começo da sessão diz a versão.
  - O que é da implementação (nomes de nós, tabelas, estado de cada bloco) fica nos documentos do projeto, como
    `docs/blocks/` e `docs/architecture/`, nunca na cópia.
- **Projeto aberto:** a árvore vem antes de qualquer melhoria, num passo próprio, com a suíte igual antes e depois.
