# Modelos de execução: CLAUDE.md, plano ativo e travas

Peças que todo projeto feito com este framework copia na raiz do repositório antes do primeiro passo de código
(framework, seção 15). Elas fazem o agente de código (Claude Code) seguir o plano aprovado: o CLAUDE.md orienta,
e as travas bloqueiam o que foge dele.

| Arquivo | Trava | O que faz |
|---|---|---|
| `AGENTS.md` | — | As regras do repositório, para qualquer agente (Claude Code, Codex, Cursor): como trabalhar, as regras do framework uma por etapa, stack, comandos, segredos e o mapa de onde está cada coisa |
| `CLAUDE.md` | — | `@AGENTS.md` na primeira linha e só o que é do Claude Code. Os dois juntos: até 200 linhas |
| `.claude/rules/` | — | Regras por caminho (`paths:`): `prompts.md` (aponta o material de Skills do modelo de cada papel), `maquina.md` e `testes.md`; carregam só quando o agente mexe naqueles arquivos |
| `docs/plans/` | — | Texto inteiro de cada plano aprovado, um arquivo por plano, e o `handoff.md` (onde o trabalho parou). Plano que muda é substituído em arquivo novo; a T4 recusa plano substituído como plano ativo |
| `docs/architecture/decisions/` | — | ADR: escolha de peça com medição |
| `config/faixas.yaml` | — | Limiares das três faixas por campo (seção 3.3) |
| `docs/decisoes/` | — | Uma decisão do responsável por arquivo, com data, motivo e o que muda |
| `docs/historico.md`, `docs/pendencias.md` | — | Passos concluídos com prova; o que está em aberto |
| `docs/plano-ativo.json` | T1 | Passo ativo, arquivos permitidos, critério, evidência e estado de cada passo, com `tipo`, `proposta` (o quê, por quê, verificado, testado, impacto), `autorizacao` (o sim é a palavra `autorizo`, escrita pelo responsável; sem ela nada se edita, nem registro) e, na correção, `causa` (etapa, fronteira, rastro), pela regra 16. No início da sessão, a trava também compara o local com o GitHub e avisa se está atrás ou com commits não enviados |
| `.claude/settings.json` + `.claude/hooks/trava.py` + `.claude/hooks/leitor.py` | T2 | Bloqueia edição sem o `autorizo` ou fora do passo, mudança no plano e nas travas, e comandos que contornam a trava. Comando de terminal que escreve, em Bash ou PowerShell (`>`, `sed -i`, `cp`, `rm`, heredoc, `Set-Content`, `Remove-Item`…), passa pela mesma regra da edição; ferramenta que age fora do repositório (MCP que muda, banco, n8n, envio por HTTP) só com o nome em `ferramentas_permitidas` do passo; `.env.keys` é recusado em comando, leitura e busca. Exige o Claude Code 2.1.295 ou mais novo (`onFailure`) |
| `.githooks/` | T3 | Recusa commit com verificação vermelha, com arquivo fora do passo, sem a linha `Passo: <id>`, ou com co-autoria que não seja a do próprio autor (uma linha `Co-Authored-By` com o nome e o e-mail do autor; sem link de sessão nem assinatura de ferramenta); com `ruff` sujo; e, pelo `trava.py conferir-passo` (regra 16), passo sem proposta ou sem o `autorizo`, correção sem causa ou sem caso novo em `tests/casos/` ou `tests/`, ou remendo em `app/` e `src/` |
| `tests/test_travas.py` | T4 | Prova que cada trava bloqueia de verdade |
| `.github/workflows/travas.yml` | T5 | Repete a conferência no GitHub, onde o agente não alcança |
| `tests/test_arquitetura.py` | T4 | Confere a estrutura padrão, o `requirements.txt` com versões fixas, o `.gitignore` e que nenhum ponto de parada ficou no código |
| `scripts/conferir_arvore.py` | T4 | Recusa arquivo ou pasta fora da árvore, pasta obrigatória vazia, `.gitignore` sem `.venv` e `pytest.ini` ao lado do `pyproject.toml`. O que é só do projeto entra em `arvore_do_projeto`, no plano ativo |
| `scripts/trazer_framework.py` | T4 | Traz o framework para `docs/framework/` (partes do texto, blocos e quadros), com o commit de origem em `VERSAO`, e recusa projeto sem a cópia ou com a cópia mudada à mão |
| `app/base.py`, `db/migrations/`, `docs/data/modelo.md`, `tests/test_base.py` | T4 | A base do cliente (seção 10.2): do campo de prompt para as tabelas, a leitura única e o teste de alcance (`python -m app.base clientes/<slug>`) |
| `app/investigar.py`, `tests/test_investigar.py`, `tests/casos/investigar/` | T4 | Responder com o que tem (seção 8.4): parte que falta, opção que muda a resposta, pergunta repetida; um caso por situação, CB-017 a CB-031 |
| `app/cache.py`, `tests/test_cache.py` | T4 | Cache da fala (seção 7.2): pergunta igual com a mesma informação reaproveita a fala aprovada; `python -m app.cache turnos.jsonl` mede o que poupa, antes e depois de ligar |
| `scripts/replay.py`, `docs/evals/FORMATO.md`, `tests/test_replay.py` | T4 | Replay em lote (anexo 4.4.1 D): as conversas registradas do projeto passam de novo pelo núcleo, sem modelo; grava o registro da rodada; turno pulado ou divergência reprova. O exemplo em `tests/casos/replay/` é inventado |
| `scripts/auditar.py`, `docs/auditorias/CRITERIOS.md`, `tests/test_auditar.py` | T2, T4 | Auditoria antes do go-live (seção 15.3): todas as conferências num comando; grava o registro do commit só com tudo verde. `--conferir` é a primeira linha do script de deploy |
| `docs/evals/rodadas/`, `tests/casos/` | — | Pastas que todo projeto tem, com um `.gitkeep` até receberem conteúdo |
| `requirements.txt` | — | Dependências com versão fixa; `pytest`, `bandit`, `ruff` e `pip-audit` sempre |
| `pyproject.toml` | T3 | Configuração do `pytest` e regras do `ruff`, as mesmas da referência do framework de IA |
| `.gitignore` | — | Segredos (`.env*`, menos o `.env.example`) e o `.claude/settings.local.json` fora do Git |
| `.gitattributes` | T3 | Mantém o fim de linha dos hooks do commit no Windows; sem ele, o shell não os roda |
| `.vscode/` | — | `pytest` no painel Testes, extensões recomendadas (Python, Python Debugger e Bandit) e configurações de depuração |

## Instalar

1. Copie as pastas e arquivos para a raiz do projeto. Ajuste o `AGENTS.md`, escreva o plano em `docs/plans/` e o
   `docs/plano-ativo.json`.
2. Traga o framework: `python scripts/trazer_framework.py <pasta do clone do framework-chatbot>`. Ele grava `docs/framework/`,
   que ninguém edita; para atualizar, rode de novo com o clone em dia.
3. No Linux ou no WSL, com o projeto em `/home`, crie o ambiente e instale as dependências: `python3 -m venv .venv && source .venv/bin/activate && python -m pip install -r requirements.txt`. Ative o `.venv` sempre antes de abrir o Claude Code. Ative a trava do Git uma vez por clone: `git config core.hooksPath .githooks`.
4. Prove as travas: `python -m pytest -q tests/test_travas.py tests/test_arquitetura.py` (todas verdes) e abra o Claude Code: a primeira
   mensagem do agente deve citar o passo ativo.
5. No GitHub, se o plano da conta permitir, proteja a branch principal exigindo o job `travas` verde.

## Estados de um passo

`planejado` → `implementado` → `validado` → `autorizado` (os mesmos do framework de IA).
Só o responsável muda o estado e o `passo_ativo`, no `docs/plano-ativo.json`. O agente só edita no passo ativo com
estado `planejado` e só publica (comandos de `exigem_autorizacao`) com o passo `autorizado`; go-live
(`exigem_auditoria`), também com a auditoria aprovada do commit. Passo implementado só volta
a ser editado se o responsável o devolver a `planejado`.

## Limites conhecidos

- Os hooks valem no Claude Code (terminal e extensões de IDE), não em chats sem esses hooks.
- A trava de comando reconhece escrita por padrões; um comando escrito para escapar pode passar. Por isso existem a
  T3, a T4 e a T5 depois dela.
- Os hooks chamam `python3`. O ambiente é o Linux; no Windows, o WSL (seção 15.8).

## Depurar no VS Code (framework, seção 15.7)

Instale as extensões recomendadas (o VS Code oferece ao abrir a pasta): **Python**, **Python Debugger** (debugpy) e **Bandit** (PyCQA), que marca no editor, ao abrir o arquivo, os riscos de segurança do código. No painel
**Testes**, use **Depurar teste** com um ponto de parada na decisão suspeita (verificador, `decidir`, tabela de
transições). Em **Executar e Depurar** há três configurações: o arquivo aberto, o arquivo de teste aberto e testes pelo
nome (`pytest -k`, por exemplo `28_` para um caso da suíte).

## Onde fica cada tipo de informação

| Informação | Lugar | Carrega |
|---|---|---|
| Regra que vale em toda sessão, para qualquer agente | `AGENTS.md` | Sempre (o CLAUDE.md importa) |
| O que é só do Claude Code (hooks, regras por caminho) | `CLAUDE.md`, abaixo do `@AGENTS.md` | Sempre |
| Regra de uma parte do código (prompts, testes, banco) | `.claude/rules/<tema>.md` com `paths:` | Quando o agente mexe naqueles arquivos |
| Plano aprovado, texto inteiro; handoff | `docs/plans/AAAA-MM-DD-<nome>.md`, `docs/plans/handoff.md` | Quando o agente abre (o mapa aponta) |
| Escolha de peça com medição | `docs/architecture/decisions/` (ADR) | Quando o agente abre |
| Limiares das faixas | `config/faixas.yaml` | Quando a máquina decide; mudança só com rodada |
| Passo ativo, escopo, critério, estado | `docs/plano-ativo.json` | Início da sessão (hook) e a cada edição (trava) |
| Decisão do responsável | `docs/decisoes/AAAA-MM-DD-<assunto>.md` | Quando o agente abre, antes de perguntar |
| Passo concluído com prova | `docs/historico.md` | Quando o agente abre |

O `trava.py conferir` soma as linhas que entram em toda sessão (CLAUDE.md, o que ele importa e as regras sem `paths`),
exige o `@AGENTS.md` e confere que cada caminho do mapa do AGENTS.md existe.

Os nomes das pastas (`docs/plans/`, `handoff.md`, `docs/architecture/decisions/`, `config/faixas.yaml`) são os mesmos do framework de IA, para que um chatbot e uma IA tenham cada coisa no mesmo lugar.
