# Gerenciamento da conversa por assuntos e Langfuse Cloud obrigatório no porte P

- **Data:** 28/12/2026
- **Quem decidiu:** Matheus Pereira Ribeiro
- **Origem:** framework de IA (MP-AI), decisões `2026-12-28-gerenciamento-da-conversa.md`,
  `2026-12-28-langfuse-obrigatorio.md` e `2026-12-28-fase-5-estrutura-e-fase-6-regenerar.md` (commits `c0c5e69` a
  `9c9a567`).
- **O que foi decidido:** o Framework Chatbot adota os nove pontos do framework de IA, adaptados ao porte P. O
  pacote do cliente é a configuração da tela "Criar ChatBot" (hoje o campo de prompt), mais os campos personalizados
  e os setores.
  1. **A conversa é gerenciada por assuntos.** Cada pedido do cliente é um assunto, com situação (`aberto`, `ativo`,
     `aguardando_cliente`, `resolvido`, `para_equipe`), pontas e fatos ditos. A conversa guarda o assunto ativo, a
     última fala enviada e a expectativa aberta. Isso substitui a posição única da seção 8.
  2. **O Interpretar tem dois passos.** No *traduzir*, o extrator não vê o estado e devolve trechos literais com ato
     e menções, sem campo de assunto, posição, setor, resposta ou transferência. No *ligar*, o código liga cada
     trecho pelas regras A1 a A5. O que sobrar o modelo aponta numa lista fechada (A6), e esse apontamento é marca
     não conferida. A fronteira F4b confere a ligação.
  3. **Regra de corte.** Marca não conferida nunca fecha assunto, transfere nem executa. Só a âncora muda o estado.
  4. **Expectativa e catálogo de perguntas.** Toda pergunta que sai vem do catálogo e é gravada como expectativa
     antes do envio. Pergunta de duplo sentido não entra no catálogo. "sim", "ok" e "não" só valem como forma
     conferida para aquele tipo de pergunta.
  5. **O Investigar é uma árvore por assunto** sobre o pacote do cliente. Assunto sem tipo, ou tipo sem dado, é
     lacuna de cobertura: vira alerta e vai para a equipe, com aviso honesto ao cliente.
  6. **As transições têm guarda** (G0 a G8 do framework de IA).
  7. **O registro do turno é só de acréscimo.**
  8. **Langfuse Cloud é obrigatório**, não self-hosted: oito scores, prompts por rótulo, gold set como dataset e o
     alerta "Volume para aprendizado".
  9. **Medição e replay entram só como estrutura.** O replay das conversas registradas vem antes de qualquer mudança
     em produção.
- **Por quê:** a posição única e a intenção única por mensagem fazem a conversa perder um pedido, ler resposta curta
  solta e transferir no meio. Os mesmos fundamentos estão no framework de IA, com fontes.
- **O que muda:** o texto do framework, as regras 3 a 5 do bloco 0 a 15, `.claude/rules/maquina.md`, a especificação
  da tela, os quadros (v1.9), o anexo 4.4.1, o Notion e a página "Reorganizar as instruções de um projeto de chatbot".
  O plano é `docs/plans/2026-12-28-gerenciamento-da-conversa.md`. Os projetos já abertos (como o `mp-chatbot-service`)
  recebem as seções como pendências. A migração do núcleo deles só acontece depois do replay.
- **Pontos do porte P, decididos em 28/12/2026:**
  - a resposta da base é escolhida pelo Investigar, em código;
  - o apontador (A6) é uma terceira chamada, só quando sobra trecho;
  - os termos de cada assunto ficam em `### ASSUNTOS`, com o passo a passo do implantador (seção 4.1.1);
  - as guardas de transição se chamam T0 a T8;
  - Langfuse Cloud vira o obrigatório O18.
