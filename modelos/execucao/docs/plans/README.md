# Planos aprovados

Um arquivo por plano, com o texto inteiro aprovado pelo responsável: `AAAA-MM-DD-<nome>.md`.

- `handoff.md`: onde o trabalho parou e o que vem depois, atualizado pelo agente ao fim de cada sessão (é o único
  arquivo desta pasta que o agente muda sozinho).
- O `docs/plano-ativo.json` aponta o plano em execução (campo `plano`) e traz os passos que as travas leem.
- Plano mudou: o responsável aprova a mudança, ela entra no arquivo do plano com data e em `mudancas` do
  `plano-ativo.json`; só então se executa.
- Plano concluído fica aqui como registro; não volta para o CLAUDE.md nem para o AGENTS.md.
