---
paths:
  - "tests/**"
---

# Testes

- Todo erro vira caso em `tests/casos/` com a saída real do modelo, antes da correção.
- Corrige-se a máquina, o verificador ou o template, nunca a expectativa para o teste passar, nem a configuração do
  cliente.
- Teste que falhou: `python -m pytest <teste> -x -l --tb=long`; relate o arquivo e a linha do ponto de parada e as
  variáveis a conferir. A depuração passo a passo é do responsável (VS Code, Python Debugger).
- Nenhum `breakpoint()` ou `pdb` fica no código.
