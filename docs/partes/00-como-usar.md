> Parte do [Framework Chatbot](https://github.com/mathpr9-code/framework-chatbot). Gerada do `FRAMEWORK.md`, o documento único: edite lá, não aqui.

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

