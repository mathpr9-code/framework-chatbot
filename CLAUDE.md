# CLAUDE.md — framework-chatbot

Repositório público e **versão oficial** do Framework Chatbot (porte P). A implementação fica num repositório privado do serviço.

## Regras

- **Commits com a identidade do autor.** Antes do primeiro commit da sessão: `git config --global user.name "Matheus Pereira Ribeiro"` e `git config --global user.email "247633548+mathpr9-code@users.noreply.github.com"`; conferir com `git config user.name`. Autor, committer e co-autor são o dono do repositório: a mensagem termina com `Co-Authored-By: Matheus Pereira Ribeiro <247633548+mathpr9-code@users.noreply.github.com>`; nenhuma co-autoria do agente, sem link de sessão e sem assinatura de ferramenta, no commit e no PR (decisão de 09/12/2026, igual ao framework de IA).
- **Nada interno aqui:** nenhum nome de cliente, tabela de banco, ID de fluxo, domínio, servidor ou dado pessoal. O texto é genérico, para qualquer helpdesk.
- **Como mudar o framework:** a mudança é feita aqui, no `FRAMEWORK.md`, em `blocos/` e em `diagramas/`: é o único texto-fonte (decisão de 30/12/2026). Depois, `python scripts/dividir_framework.py` regera `docs/partes/` e `prompts/`, que não se editam. Os projetos recebem a cópia em `docs/framework/`, com `modelos/execucao/scripts/trazer_framework.py`. Os quadros são gerados por `scripts/diagramas/canvas_chatbot.py` e `fluxo_chatbot.py`: muda-se o texto lá, roda-se e olha-se a imagem inteira; o `.excalidraw.json` e a prévia `.png` não se editam à mão. Conferir o `git diff` antes do commit.
- Toda mudança do framework é registrada também no Notion (página de consulta), com data.
- Mensagens de commit em português, dizendo o que mudou.

## Etapas do framework como regras (v2.14, 30/12/2026)

Quem usa este framework para implantar um chatbot segue estas regras, na ordem, sem pular nenhuma:

1. Escolha Chatbot × IA (2.1) antes de qualquer configuração.
2. Obrigatórios O1 a O18 (3.1) valem para todo cliente.
   - **O LLM traduz; o código verifica, decide e executa** (3.2): toda LLM tem verificador em código na entrada e na saída; o extrator devolve trechos literais com ato, nunca julgamento nem decisão, e não recebe o estado nem o histórico.
3. Modelos de texto: Claude Haiku 5.5 e Gemini 3.5 Flash-Lite, um reserva testada do outro; o de cada papel é escolha do arquiteto, medida (4.2); esforço de pensamento fixo por chamada, nunca temperatura nem prefill (3.2); material da página de Skills antes de prompt, chamada ou parâmetro (4.2). Decisões do cliente saem das informações dele (4.3).
4. **Medir antes de escolher** (4.4): nenhum modelo, prompt ou peça da busca entra sem rodada com critério escrito antes e resultado guardado em `clientes/<slug>/medicoes/`.
5. Controle do turno (5.1, 8 a 8.8): carregar contexto → regra em código → extrator (traduz em trechos, sem ver o estado) → verificador em código → ligar em código (A1 a A5; o resto é marca não conferida, F4b) → árvore por assunto com a busca → guardas T0 a T8 → pergunta do catálogo gravada como expectativa.
   - **Gerenciamento por assuntos** (8 a 8.8): um assunto ativo por vez; marca não conferida nunca fecha, transfere nem coleta; termos de cada assunto escritos pelo implantador (4.1.1); lacuna de cobertura vira alerta e equipe; registro do turno só de acréscimo; **Langfuse Cloud obrigatório** (O18, 8.7); replay antes de mudança em produção (anexo 4.4.1).
   - **Base do cliente** (10.2, 8.4): escrita só no campo de prompt, com dono, responsável, data e validade; responde com o que tem, diz o que falta, e a pergunta repetida é explicada de outro jeito antes de transferir.
6. **O payload do narrador é orientação da máquina, nunca frase** (7.1); variáveis chegam resolvidas. Fala reaproveitada só com chave exata (7.2).
7. Tom fixo (11.1) e **conversas de referência com evals E1 a E4** (11.2): o tom do cliente vem de conversas reais anonimizadas, como comportamento, e é provado por medição e leitura humana cega.
   - **Piso de hospitalidade** (11.3): toda conversa escuta, responde primeiro, varia a fala, deixa a porta aberta de leve e lê o momento do cliente; abertura com convite de descoberta, "você" formal sem "te", emoji só se liberado; portões G1 a G5 e regras R-F1 a R-F10 em código, rubrica de doze critérios; skill `hospitalidade-conversacional` em `modelos/execucao/`.
8. Etapa 0 completa (12), com o passo 0.6b de medição e o gate, antes de qualquer coisa ir para produção.
9. **Execução pelo agente de código** (15): instruções em três camadas (15.1: `AGENTS.md` como fonte única, `CLAUDE.md` com `@AGENTS.md`, juntos até 200 linhas; regras por caminho em `.claude/rules/`; planos, decisões, histórico e pendências em `docs/`), plano em `docs/plano-ativo.json` e as travas T1 a T5 de `modelos/execucao/`, com cada bloqueio provado, antes do primeiro passo de código. Decisões de julgamento por sinais em três faixas (3.3).
   - **Stack padrão** (15.8): Python, `pytest` obrigatório, Bandit na segurança do código, `requirements.txt` com versão fixa, `CLAUDE.md` e `.claude/` (settings e hooks) na raiz, conferidos por `tests/test_arquitetura.py`; árvore de pastas única, conferida por `scripts/conferir_arvore.py`.
   - **Depuração** (15.7): erro vira caso; o agente roda `pytest -x -l --tb=long` e aponta onde pôr o ponto de parada; o responsável depura no VS Code (Python, Python Debugger e Bandit).
   - **Regra 17 e auditoria** (15.3): comando que mexe no que é do responsável, ele roda; go-live só com a auditoria aprovada do commit e o passo `autorizado`.
   - **Ambiente** (15.8): Linux; no Windows, WSL 2, com um `.venv` por projeto.
10. Depois do go-live (11.2.5): transferências, dúvidas sem resposta e falas reclamadas viram entradas, perguntas-ouro ou casos; revisão mensal.
