# Hospitalidade conversacional no porte P

- **Data:** 15/12/2026
- **Quem decidiu:** o responsável pelo framework.
- **O que foi decidido:** a hospitalidade conversacional do framework de IA (seção "Hospitalidade conversacional — o
  piso de toda conversa", 15/12/2026, com base na pesquisa "a anfitriã que conversa") entra no Framework Chatbot, para
  todo chatbot que sai do fluxo nascer com o mesmo padrão de falar, explicar e ler o momento do cliente:
  1. seção 11.3 nova: três camadas (fatos e conduta, voz do cliente, piso), os dez comportamentos, tratamento padrão
     ("você" formal, sem "te"; "o senhor / a senhora" quando o cliente usar), emoji desligado por padrão, abertura com
     convite de descoberta no lugar do "como posso ajudar?" fixo, encerramento com a porta aberta sem pergunta, forma
     no WhatsApp, leitura do momento, gold set elevado e a rubrica de doze critérios com os portões G1 a G5 e as
     regras de forma R-F1 a R-F10, adaptados ao porte P;
  2. o que a tela "Criar ChatBot" e o guia do implantador passam a orientar nas boas-vindas e no encerramento, com aviso
     (não bloqueio) para fórmula fixa e emoji sem decisão;
  3. as evals E3 e E4 (seção 11.2.4), o passo 0.5, o teste de mesa e o gate da Etapa 0 passam a cobrar o piso;
  4. "posso te transferir?" passa a "posso transferir você?" em todo o texto;
  5. regra 10 do `modelos/execucao/AGENTS.md` e skill `hospitalidade-conversacional` em
     `modelos/execucao/.claude/skills/`, apontada pela regra de prompts.
- **O que fica em aberto:** quatro regras anteriores do porte P contrariam o piso e ficam registradas na seção 11.3
  como pontos em aberto, decididos por projeto: pedido de pessoa sem motivo (o chatbot pergunta o motivo antes de
  transferir), "posso ajudar em algo mais?" antes de transferir, a leitura do momento completa (hoje só `reclama`,
  `despede` e a abertura de reclamação; `pressa`, `duvida`, `celebracao` e `delicado` são pendência) e a gentileza
  ("por favor" e agradecimento sempre, contra uma gentileza por mensagem).
- **Por quê:** o porte P tinha tom fixo e voz por cliente, mas nada que garantisse o nível de acolhimento quando o
  cliente não traz conversas boas, e várias fórmulas fixas ("como posso ajudar?", "posso ajudar em algo mais?").
- **O que muda:** `FRAMEWORK.md` (v2.12), `README.md`, `CLAUDE.md`, `modelos/execucao/` (AGENTS.md, regra de prompts,
  skill) e a página de consulta, no mesmo dia. No serviço de referência, o código (verificador do narrador, régua de
  tom, casos, prompt do narrador, leitura do momento) muda em passos próprios, com linha de base e rodada antes e depois.
