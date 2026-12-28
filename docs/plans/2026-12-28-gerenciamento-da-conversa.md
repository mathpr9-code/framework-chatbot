# Gerenciamento da conversa e Langfuse Cloud no Framework Chatbot (2.13)

Estado: **C1 a C6 feitos em 28/12/2026; C7 (Notion e página de reorganizar) em seguida**. A decisão está em `docs/decisoes/2026-12-28-gerenciamento-da-conversa.md`.
O ponto de partida é o commit `c33867f`. A fonte é o MP-AI no `main` (`9c9a567`).

O texto-fonte é `mp-chatbot-service/docs/framework-chatbot.md`. Ele é publicado aqui com `scripts/publicar_framework.py`,
e cada passo leva um commit nos dois repositórios no mesmo dia.

## Portão 0 — decisões do porte P (antes de qualquer texto)

1. **Escolha da resposta da base.** Hoje o extrator aponta a `entrada` entre os 8 candidatos da busca. No modelo novo,
   o extrator não aponta nada. Quem escolhe a resposta passa a ser o Investigar (código sobre a busca), ou a chamada
   de apontamento A6 com marca não conferida? A marca pode responder dizendo o que entendeu, mas não fecha o assunto.
2. **Limite de chamadas por turno.** Hoje são no máximo duas (extrator e narrador). O A6 é mais uma chamada, só
   quando sobra trecho sem âncora. A pergunta é se ela entra como terceira chamada condicional ou dentro da mesma
   chamada do extrator (o que contraria "sem ver o estado").
3. **Pacote do cliente no campo de prompt.** `### ASSUNTOS` ganha termos por assunto, perguntas do catálogo e formas
   conferidas. Isso pode ser feito com seções novas no campo de prompt, com termos sugeridos pela máquina a partir do
   SOBRE e aprovados no gate, ou só na especificação da tela por enquanto.
4. **Nome das guardas.** G1 a G5 já são os portões de hospitalidade (11.3). As guardas de transição passam a se
   chamar T0 a T8 no porte P, ou os portões é que mudam de nome.

### Respostas do Matheus (28/12/2026)

1. A resposta da base é escolhida pelo Investigar, em código (reranker e atributo pedido). Sem candidato claro, a
   ponta fica `a_esclarecer` ou vira lacuna de cobertura.
2. O A6 entra como terceira chamada condicional, só quando sobra trecho sem âncora. O extrator continua sem ver o
   estado.
3. Os termos ficam na linha do assunto (`| termos: …` em `### ASSUNTOS`), escritos pelo implantador e conferidos no gate. O framework traz o passo a passo na seção 4.1.1, a pedido do Matheus: "precisamos alinhar isso no documento também para o implantador ter essa ideia e detalhar bem como ele deve fazer". O catálogo de perguntas e as formas conferidas são fixos no framework (8.5).
4. As guardas de transição se chamam T0 a T8 no porte P. G1 a G5 continuam sendo os portões de hospitalidade.

## Passos

| Passo | O quê | Onde |
|---|---|---|
| C1 | Esta decisão e este plano | `docs/decisoes/`, `docs/plans/` |
| C2a | Fundação: seção 3.2 (extrator só traduz, sem estado), 3.3 (âncora, fora da lista, marca não conferida), fronteiras com F4b, seção 8 (estado por assunto, expectativa, guardas, TUR-001 a TUR-005), 8.1 e 8.2 reescritas como guardas | `framework-chatbot.md` |
| C2b | As seis etapas: 5 e 5.1 (traduzir + ligar; passos 1 a 8 da máquina mantidos, com a leitura em dois passos), seção "Ligar" no Interpretar, "A árvore por assunto" no Investigar (10 e 10.1 viram fonte do pacote), catálogo de perguntas no Esclarecer (7.1), transferência só com aceite (9), lacuna de cobertura | `framework-chatbot.md` |
| C2c | Controle: registro do turno só de acréscimo, "Implementação do Langfuse" (Cloud, sessão, trace, observações, `agente_id`, oito scores, prompts por rótulo, dataset, alerta de volume); casos novos da suíte (dois pedidos numa mensagem; dúvida no meio do assunto; "ok" depois do check × depois do anúncio; marca não conferida não fecha; lacuna de cobertura); Etapa 0 (0.5, 0.7, 0.8 e gate com pacote e catálogo) | `framework-chatbot.md` |
| C3 | Regras 3, 4 e 5 do bloco 0 a 15 no vocabulário novo e regra do Langfuse; `.claude/rules/maquina.md`; `tests/test_arquitetura.py` se precisar; linha de soma ≤ 200 conferida | `modelos/execucao/` |
| C4 | Tela "Criar ChatBot": "Configurações de IA" gera o pacote do cliente; mockup | serviço: `docs/tela/` |
| C5 | Canvas e fluxo v1.9: traduzir/ligar, F4b, guardas, pacote, expectativa; PNG regerado e conferido | `diagramas/` e `docs/architecture/diagrams/` |
| C6 | Anexo 4.4.1: medição da tradução por modelo e replay das conversas registradas, formato de partida do gold set | `framework-chatbot.md` |
| C7 | Publicar (FRAMEWORK, README 2.13, CLAUDE.md, quadros); Notion do framework (0.20, edição pontual); página "Reorganizar…": versão 28/12, linhas em "O que mudou", conflitos novos, passos novos; prompt entregue igual ao Notion | Notion |

Portão de cada passo: o diff é conferido e a busca não acha "posição única", "pergunta_aberta" ou "entrada" no
sentido antigo; o `trava.py conferir` e o pytest do modelo ficam verdes; o commit sai com o autor Matheus.

## Para os projetos abertos

No `mp-chatbot-service`, as seções novas entram como linhas em `docs/pendencias.md` e como passos `planejado` (M1 a M8
da migração, depois de H1 a H8), pelo roteiro "Alinhar ao framework, tópico a tópico". A migração do núcleo só vem
depois do replay das conversas registradas, e nada vai ao cliente antes de testado e auditado.
