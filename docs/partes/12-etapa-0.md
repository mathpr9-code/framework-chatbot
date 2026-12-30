> Parte do [Framework Chatbot](https://github.com/mathpr9-code/framework-chatbot). Gerada do `FRAMEWORK.md`, o documento único: edite lá, não aqui.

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

