# Cache da fala, com chave exata

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro (`autorizo D9`, 17h28)
**Origem:** MP-AI, decisão de 30/12/2026 (`cache-de-resposta`), que vale para IA e chatbot.

## Decisão

1. Pergunta igual, com a mesma informação na base, reaproveita a fala já aprovada, sem chamar o narrador.
2. Tudo o que o narrador recebe está na chave. Nada é comparado por semelhança.
3. O framework traz o código e o modo de medir. Cada projeto mede com os turnos dele e só então liga.

## Diferenças para o MP-AI

- **A pergunta do cliente entra na chave.** Lá, cada fato é pequeno (um horário, um preço), e a chave são os fatos. No porte P, a resposta da base é
  um bloco que atende várias perguntas: com a chave só do bloco, "Sim, abrimos no sábado" sairia para "qual o horário?".
- **O texto da resposta entra na chave, e não só a data.** No chatbot a data é escrita à mão no campo de prompt; quem muda o texto e esquece a
  data continuaria servindo a fala antiga.
- **A fala guardada passa de novo pelo verificador** antes de sair.
- **Dá para medir antes de ligar:** o registro do turno grava a chave com o cache desligado.

## O preço da escolha

A chave exata acerta menos do que a comparação por semelhança: a mesma dúvida com outras palavras gera de novo. Se a medição de um projeto mostrar
pouca repetição, o cache não entra nele.

## Fonte

Redis, [LangCache concepts](https://redis.io/docs/latest/develop/ai/langcache/concepts/index.html.md), consultada em 30/12/2026: na chave exata, o cache não
traz risco de resposta errada; na semelhança, um falso positivo pode devolver a resposta errada.
