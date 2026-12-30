# Versão mais recente ao fixar, e Linux como ambiente de trabalho

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro (`autorizo D8`, 17h24)
**Origem:** MP-AI, decisões de 30/12/2026 (`pytest-e-versao-mais-recente` e `trabalhar-no-linux-pelo-wsl`).

## Decisão

1. Antes de fixar ou manter uma versão, confere-se no PyPI se é a mais recente. O `requirements.txt` diz isso no topo.
2. O ambiente de trabalho é o Linux. No Windows, o WSL 2, com o projeto na pasta do Linux.

## Como ficou no porte P

- `ruff` 0.17.8. As mudanças da 0.17 são nos padrões da ferramenta; o `pyproject.toml` fixa as regras e a versão do Python, e nada mudou no
  resultado.
- Os hooks do `settings.json` chamam `python3`: o Ubuntu não tem `python` fora do `.venv`, e, com `onFailure: "block"`, a trava bloquearia
  toda edição por não achar o programa.
- O início da sessão avisa quando o ambiente não bate; quem reprova é a auditoria (seção 15.3).
- Versão nova publicada depois não reprova a auditoria. Senão, o go-live pararia por causa do calendário dos outros.

## Fontes

- PyPI, consultado em 30/12/2026: [pytest](https://pypi.org/project/pytest/), [bandit](https://pypi.org/project/bandit/),
  [ruff](https://pypi.org/project/ruff/), [pip-audit](https://pypi.org/project/pip-audit/).
- ruff, [Breaking Changes](https://github.com/astral-sh/ruff/blob/main/BREAKING_CHANGES.md).
- Microsoft, [Working across Windows and Linux file systems](https://learn.microsoft.com/en-us/windows/wsl/filesystems) e
  [Set up a WSL development environment](https://learn.microsoft.com/en-us/windows/wsl/setup/environment).
- Anthropic, [Claude Code, setup](https://code.claude.com/docs/en/setup).
