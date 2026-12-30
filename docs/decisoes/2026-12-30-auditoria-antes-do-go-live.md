# Auditoria antes do go-live, num comando só

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro (`autorizo D7`, 17h11)
**Origem:** MP-AI, decisão de 29/12/2026 (`scripts/auditar.py` e `docs/auditorias/CRITERIOS.md`).

## Decisão

1. `python scripts/auditar.py` roda todas as conferências sobre um commit e grava o registro só com tudo verde.
2. O go-live exige a auditoria aprovada daquele commit **e** o passo `autorizado`. O agente não publica sem os dois, e o script de
   deploy confere de novo no servidor.
3. O comando não pula item. O que não der para corrigir vai ao responsável.

## Diferenças para o MP-AI

- **Teste de alcance de cada cliente** entra na auditoria, porque no porte P a base do cliente é o que mais muda.
- **O go-live é trava, não só texto:** a T2 recusa os comandos de `exigem_auditoria`, e `--conferir` olha também o estado do passo e
  mudança fora do commit, porque o Docker monta a imagem com o que está na pasta.
- **O registro precisa ter todos os itens de hoje, verdes.** Item novo nos critérios invalida auditoria antiga.
- **`git push` continua só com o passo `autorizado`,** sem auditoria: o registro dela também precisa ser enviado.
