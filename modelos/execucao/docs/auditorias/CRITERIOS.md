# Critérios da auditoria antes do go-live

`python scripts/auditar.py`, com o `requirements.txt` instalado e tudo no commit. O registro só é gravado com todos os itens
verdes, e só pelo comando: esta pasta é protegida pela T2.

| Item | Critério | Quem confere |
|---|---|---|
| Tudo no commit | Nada fora do commit, menos os registros que as ferramentas gravam | Git |
| Bibliotecas | Toda linha do `requirements.txt` com versão fixa e igual à instalada | `auditar.py` |
| Compatibilidade | Nenhum conflito entre as bibliotecas instaladas | `pip check` |
| Vulnerabilidades | Nenhuma dependência com vulnerabilidade conhecida | `pip-audit` (precisa de internet) |
| Testes | Suíte inteira verde, com a prova das travas e a cópia do framework | `pytest` |
| Código limpo | Nenhum aviso | `ruff` |
| Segurança do código | Nenhum achado de severidade média ou alta | Bandit |
| Plano e instruções | Plano que vale, instruções até 200 linhas, mapa sem caminho quebrado | `trava.py conferir` |
| Passo ativo | Proposta completa, `autorizo`, causa e caso na correção, nenhum remendo | `trava.py conferir-passo` |
| Árvore do projeto | Cada coisa no seu lugar | `conferir_arvore.py` |
| Alcance da base | Em cada cliente, toda pergunta chega a uma resposta em dia, com dono | `python -m app.base` |
| Replay | Rodada aprovada, ou `"replay": null` no plano quando não há conversas registradas | `replay.py` |

O comando não tem opção para pular item. O que não der para corrigir vai ao responsável antes do go-live.

O que a auditoria **não** prova: o modelo (rodadas da seção 4.4) e o gate do cliente (`clientes/<slug>/gate-0.md`), que têm
leitura humana.

## Ordem do go-live

1. Código no commit; `python scripts/auditar.py`; o registro entra no commit seguinte.
2. O responsável lê o registro e marca o passo como `autorizado` no plano.
3. O script de deploy começa por `python3 scripts/auditar.py --conferir || exit 1`. Mudou qualquer arquivo além dos registros e do
   plano: audita-se de novo.
