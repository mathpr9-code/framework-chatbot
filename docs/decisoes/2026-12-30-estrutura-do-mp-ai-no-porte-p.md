# Estrutura do MP-AI de 30/12 no Framework Chatbot

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro (`autorizo D1`, 16h30, sobre o diagnóstico D1 a D12)
**Origem:** MP-AI, commit `95750a2`, decisões de 29/12 e 30/12/2026, que valem para IA e chatbot.

## Decisão

1. O Framework Chatbot recebe a estrutura do MP-AI em passos, D1 a D12, um por vez, cada um com o seu `autorizo`.
   Plano: `docs/plans/2026-12-30-estrutura-do-mp-ai.md`.
2. **Texto-fonte num lugar só.** O texto do framework passa a morar neste repositório; o repositório do serviço recebe a
   cópia, em `docs/framework/`, com a versão de origem. Executado no D3; até lá, o texto continua saindo do serviço.
3. **A árvore é a do MP-AI, adaptada ao porte P.** Ficam `app/` (no lugar de `src/`), `tests/casos/` (no lugar de
   `tests/error_suite/cases/`) e `.githooks/` (no lugar de `scripts/pre-commit`). Entram na árvore os arquivos de
   Docker, `deploy/`, `.github/` e `clientes/`. As migrações ficam em `db/migrations/`.
4. **Envio ao GitHub.** O `autorizo` de cada passo inclui o commit e o envio dos dois repositórios de texto (este e o
   texto-fonte no serviço), porque o trabalho é feito num ambiente em que o Matheus não tem terminal. Deploy, banco, n8n
   e segredos continuam só dele.

## Por quê

A estrutura vem antes das melhorias: arquivo fora do lugar e plano ambíguo tiram do agente a referência do que vale.
Trocar o nome de `app/`, `tests/casos/` e `.githooks/` mexeria em imports, Docker e travas de um serviço já no ar, sem
ganho para o atendimento. Dois textos do framework mantidos em paralelo se separam com o tempo.

## O que muda no D1

`modelos/execucao/` (pastas, `scripts/conferir_arvore.py`, `pyproject.toml`, provas), as seções 12.2, 15.6 e 15.8, o
README e o Notion. Nenhum chatbot muda: o serviço recebe tudo pelo prompt, no D12.

## Complemento, D3 (`autorizo D3`, 30/12/2026, 16h39)

- **Texto-fonte:** `FRAMEWORK.md`, `blocos/` e `diagramas/`, só neste repositório. `docs/partes/` e `prompts/` são gerados.
- **Cópia no projeto:** `docs/framework/` recebe as partes, os READMEs dos blocos e os quadros, com `VERSAO` (commit de
  origem e soma do conteúdo). O MP-AI leva só as partes; aqui vão também blocos e quadros, porque o prompt de partida
  manda ler os blocos e copiar o quadro.
- **A cópia não se edita:** a T2 protege a pasta, e a T4 recusa projeto sem a cópia, sem versão ou com a cópia mudada.
- **O que é da implementação** (nomes de nós, tabelas, estado de cada bloco) fica nos documentos do serviço, que
  deixa de publicar o texto.
