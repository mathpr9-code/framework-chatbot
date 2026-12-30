# Modelo de dados — o que o chatbot responde e o que ele coleta

Seção 10.2 do framework. Este arquivo diz quem decide e quem mantém cada tabela, e por onde a máquina lê. O modelo muda
por migração nova em `db/migrations/`, com este arquivo atualizado no mesmo commit.

## De onde vem cada coisa

```txt
campo de prompt (o único lugar onde se escreve)
├── ### SOBRE A EMPRESA ── resposta   (um bloco, uma pergunta ou um item de catálogo por linha)
├── ### CAMPOS ─────────── campo      (campo personalizado, ou dado que vai só para a nota)
└── ### ASSUNTOS ───────── assunto ── coleta (o que ele pede ou marca, na ordem)
```

`app/base.py` lê o texto e troca a base do chatbot inteira, numa transação. Ninguém edita as tabelas à mão.

## Tabelas

| Tabela | Que pergunta responde | Quem decide (dono) | Quem mantém (responsável) |
|---|---|---|---|
| `resposta` | O que o chatbot pode dizer | Na linha do bloco (`Dono:`) | Na linha do bloco (`Responsável:`) |
| `campo` | Que dado se guarda, e onde | <nome ou função no cliente> | <quem administra os campos na Desk> |
| `assunto` | O que o cliente pede, e que setor atende | <nome ou função no cliente> | <implantador> |
| `coleta` | O que pedir em cada assunto, e em que ordem | <nome ou função no cliente> | <implantador> |
| `chatbot`, `migracao` | De quem é a base; que migrações já rodaram | <responsável pelo serviço> | <responsável pelo serviço> |

## A leitura da máquina

| Função | Quem usa | O que devolve |
|---|---|---|
| `respostas_em_dia` | Busca, Investigar, narrador | As respostas do chatbot que não venceram, com dono, responsável, data e validade |
| `campos_do_assunto` | Coleta | O que o assunto pede ou marca, na ordem, e se vai para campo ou só para a nota |

## O que é conferido

| Conferência | O que recusa | Quando |
|---|---|---|
| Restrições do banco | Duplicado, vazio, fora da lista, referência que não existe, validade antes da atualização | Ao gravar; `tests/test_base.py` |
| Alcance | Resposta sem dono, responsável ou data; vencida; repetida; sem pergunta-ouro. Pergunta que aponta resposta inexistente. Campo que ninguém preenche | `python -m app.base clientes/<slug>`, no gate e a cada mudança do campo de prompt |

Resposta sem a linha do dono é dita, com aviso no diagnóstico; o gate não passa sem ela.

## No Postgres do serviço

- A mesma migração roda no Postgres. O isolamento por empresa (RLS) entra em migração própria do serviço, porque depende
  do papel de banco dele.
- Serviço que já grava as respostas no índice da busca acrescenta lá as colunas de dono, responsável, data e validade,
  por migração. Uma segunda tabela com o mesmo texto seria o mesmo fato em dois lugares.
