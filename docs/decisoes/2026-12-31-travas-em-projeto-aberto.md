# As travas valem dentro de um projeto de verdade

**Data:** 31/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro (`autorizo a correção e o prompt`, 12h55, no D12)
**Origem:** ensaio da instalação do modelo numa cópia descartável de um projeto aberto

## Decisão

1. A verificação do commit roda sem as variáveis `GIT_*` que o Git passa ao gancho.
2. Os testes da auditoria copiam o projeto sem o `.git` e sem `clientes/`, e leem a versão fixa de biblioteca com extras (`psycopg[binary,pool]==`).
3. Os testes do replay valem com `tests/` sendo pacote ou não.
4. O `pyproject.toml` declara os pacotes do projeto para a ordem dos imports.
5. Mudança nas travas é ensaiada numa cópia de um projeto aberto, com um commit de verdade passando pelos ganchos.

## Por quê

O modelo só tinha sido provado sozinho, onde a suíte roda fora do gancho. No gancho, `GIT_INDEX_FILE` aponta para o índice do commit em
andamento; o teste que cria repositório mexia nesse índice, a suíte ficava vermelha só ali, e o commit certo era recusado.

## O que muda para quem já copiou o modelo

`.githooks/travas_git.py`, `pyproject.toml`, `tests/test_travas.py`, `tests/test_auditar.py` e `tests/test_replay.py`.
