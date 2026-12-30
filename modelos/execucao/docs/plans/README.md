# Planos aprovados

Um arquivo por plano, com o texto inteiro aprovado pelo responsável: `AAAA-MM-DD-<nome>.md`.

- `handoff.md`: onde o trabalho parou e o que vem depois, atualizado pelo agente ao fim de cada sessão (é o único
  arquivo desta pasta que o agente muda sozinho).
- O `docs/plano-ativo.json` aponta o plano em execução (campo `plano`) e traz os passos que as travas leem.
- **Plano que muda não é editado: é substituído.** Mudou o escopo, a ordem, um passo ou um critério:
  1. a decisão vai para `docs/decisoes/`, com data e motivo;
  2. o plano novo vai para um arquivo novo e traz no começo a linha **Substitui:** com o nome do antigo entre crases;
  3. o antigo fica aqui e ganha no começo a linha **Substituído por** com o nome do novo entre crases e a data;
  4. o responsável aponta o `plano-ativo.json` para o novo e anota a troca em `mudancas`.
- As marcas valem nas 12 primeiras linhas. O início da sessão diz qual plano vale, e o `trava.py conferir` recusa plano
  substituído como plano ativo. Marcar o estado de um passo não é mudar o plano.
- Plano concluído fica aqui como registro; não volta para o CLAUDE.md nem para o AGENTS.md.
