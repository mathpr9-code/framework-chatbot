# Histórico

Passos concluídos no repositório do Framework Chatbot, com data e prova.

- **28/12/2026, Framework 2.13: conversa gerenciada por assuntos e Langfuse Cloud obrigatório.**
  - Decisão: `docs/decisoes/2026-12-28-gerenciamento-da-conversa.md`; plano: `docs/plans/2026-12-28-gerenciamento-da-conversa.md`.
  - Commits: `5796469` aqui e `55ffcf8` no serviço.
- **28/12/2026, regra 16 como trava: perguntar com contexto, corrigir na causa, sem remendo.**
  - Decisão: `docs/decisoes/2026-12-28-regra-16-perguntar-causa-sem-remendo.md`.
  - Lint mecânico do modelo em commit separado (`fcdd8cc`): 15 PLW1510, 4 E741 e 1 RUF005.
  - Novos no modelo: `trava.py conferir-passo`, `ruff` no pre-commit e no CI, `pyproject.toml`, e os campos `tipo`, `proposta` e `causa` no `plano-ativo.json`.
  - Prova:
    - pytest do modelo com 65 provas (antes, 56);
    - `ruff check .` limpo, Bandit limpo, `trava.py conferir .` e `trava.py conferir-passo .` ok;
    - num repositório de teste, o commit com `FIXME` foi recusado, o com `import` não usado também, e a correção sem causa e sem caso foi recusada com as duas faltas.
- **28/12/2026, complemento da regra 16: o sim é `autorizo`, e o terminal passa pela trava.**
  - Decisão: complemento em `docs/decisoes/2026-12-28-regra-16-perguntar-causa-sem-remendo.md`.
  - Prova: 109 provas (antes, 65); `ruff`, Bandit, `trava.py conferir .` e `trava.py conferir-passo .` limpos.
  - Corrigido no mesmo dia por decisão do Matheus: os registros também dependem do `autorizo`.
- **28/12/2026, a trava lê o comando, em Bash e em PowerShell.**
  - Decisão: segundo complemento em `docs/decisoes/2026-12-28-regra-16-perguntar-causa-sem-remendo.md`.
  - Prova: 45 casos novos vermelhos na trava anterior; 223 provas verdes na nova (antes, 109); `ruff`, Bandit, `trava.py conferir .` e `trava.py conferir-passo .` limpos.
- **28/12/2026, todo `git push` é publicação, e o hook do commit vale no Windows.**
  - Decisão: terceiro complemento em `docs/decisoes/2026-12-28-regra-16-perguntar-causa-sem-remendo.md`.
  - Prova: casos novos vermelhos antes da correção; 228 provas verdes (antes, 223).
- **28/12/2026, a leitura que chega às chaves sem citar o nome é bloqueada, e a leitura comum no PowerShell passa.**
  - Decisão: quarto complemento em `docs/decisoes/2026-12-28-regra-16-perguntar-causa-sem-remendo.md`.
  - Prova: 19 casos vermelhos antes da correção; 267 provas verdes (antes, 228).
- **30/12/2026, D1: árvore do projeto no modelo de execução.**
  - Decisão: `docs/decisoes/2026-12-30-estrutura-do-mp-ai-no-porte-p.md`; plano: `docs/plans/2026-12-30-estrutura-do-mp-ai.md`.
  - Prova: 19 provas vermelhas antes; 285 verdes (antes, 267); `scripts/conferir_arvore.py`, `ruff`, Bandit e as conferências da trava limpos.
- **30/12/2026, D2: plano que muda é substituído, nunca editado.**
  - Autorizado pelo Matheus às 16h34; plano: `docs/plans/2026-12-30-estrutura-do-mp-ai.md`.
  - Além da conferência do MP-AI: plano antigo sem a marca "Substituído por" também é recusado.
  - Prova: provas novas vermelhas antes; 292 verdes (antes, 285).
- **30/12/2026, D3: o texto-fonte mora aqui, e o projeto recebe a cópia com a versão.**
  - Autorizado pelo Matheus às 16h39; decisão: complemento em `docs/decisoes/2026-12-30-estrutura-do-mp-ai-no-porte-p.md`.
  - Novos: `scripts/dividir_framework.py`, `docs/partes/` e `modelos/execucao/scripts/trazer_framework.py`.
  - Três nomes de tabela do helpdesk que ainda estavam em `blocos/` saíram do texto público, e também dois nomes de cliente.
  - Prova: 306 provas verdes (antes, 292); com a conferência desligada de propósito, as provas dela falham.
