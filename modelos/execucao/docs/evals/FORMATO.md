# Formato do replay e do registro da rodada

Framework, anexo 4.4.1 D. As conversas ficam em `clientes/<slug>/replay/*.jsonl`, só no repositório privado do projeto.
Dado pessoal é trocado por um fictício válido antes de entrar.

## Conversa registrada: uma linha por fala, na ordem

```json
{"conversa": "c1", "mensagem": "quero a segunda via do boleto", "traducao": [{"trecho": "quero a segunda via do boleto", "ato": "pedido"}], "apontamentos": [], "movimento": "ask", "guarda": "T5", "ligacoes": ["Segunda via do boleto"]}
{"conversa": "c1", "autor": "equipe", "mensagem": "Pode me passar o CPF, por favor?"}
```

| Campo | O que é |
|---|---|
| `conversa`, `mensagem` | Obrigatórios. A linha sem um deles é ilegível e reprova a rodada |
| `autor` | `cliente` (padrão), `chatbot` ou `equipe`. Fala que não é do cliente passa pelo núcleo, para a expectativa existir como existiu, e não é comparada |
| `traducao` | O que o extrator devolveu na época. Vazia quando o código resolveu sozinho; `null` quando a leitura falhou. **Ausente, o turno é pulado**, e o resto da conversa também |
| `movimento` | O que o chatbot fez na época. Ausente, o turno é pulado |
| `guarda`, `ligacoes` | Comparadas quando a linha traz; registro antigo pode não ter |
| Outros campos | Vão ao núcleo como estão: apontamentos, dia e hora do turno, candidatos da busca |

## O núcleo

Uma função do projeto, `(estado, turno) -> (estado, decisão)`. O estado começa em `None`; `turno` é a linha acima; a decisão traz
`movimento`, `guarda` e `ligacoes`. Ela usa o dia e a hora do registro, nunca o relógio, e não chama modelo nem banco.

## Registro da rodada (`docs/evals/rodadas/*.json`)

| Campo | O que diz |
|---|---|
| `commit` | O commit que rodou; `+mudancas` quando havia código fora do commit |
| `base` | Nome, quantidade de arquivos e soma (SHA-256) |
| `lidos`, `rodados`, `pulados` | Quantas linhas havia, quantos turnos foram comparados e quais ficaram de fora, com o motivo |
| `comparados` | Quantas vezes cada campo foi comparado |
| `divergencias` | Conversa, turno e o que mudou (`era`, `agora`), sem a mensagem do cliente |
| `aprovado` | Verdadeiro só com turno rodado, nenhum pulado e nenhuma divergência |

Cada rodada é um arquivo novo; a reprovada também fica.
