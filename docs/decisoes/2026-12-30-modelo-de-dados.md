# Modelo de dados do chatbot

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro (`autorizo D4`, 16h46)
**Origem:** MP-AI, decisão `2026-12-29-modelo-de-dados-auditoria-e-arvore.md`, que vale para IA e chatbot.

## Decisão

1. O que o chatbot responde e o que ele coleta moram em tabela, com dono, responsável, data e, quando vence, validade.
2. **Escreve-se num lugar só, o campo de prompt.** As tabelas e o `respostas.yaml` do cliente são gerados dele. Antes, o
   `respostas.yaml` era preenchido à mão, com o mesmo texto outra vez.
3. A linha do bloco passa a ser `Dono: … | Responsável: … | Atualizado: dd/mm/aaaa | Vale até: dd/mm/aaaa`, com a
   validade opcional.
4. A máquina lê por uma porta só (`app/base.py`). Resposta vencida não é dita: vira lacuna de cobertura e vai à equipe.
5. O teste de alcance (`python -m app.base clientes/<slug>`) entra no gate da Etapa 0 e roda a cada mudança do campo de
   prompt. Fica fora do `pytest`: uma promoção que vence não pode travar o commit de outra coisa.

## O que é diferente do MP-AI

- Lá o banco do cliente é a fonte; no porte P a fonte é o campo de prompt, porque não há sistema para consultar.
- Continua valendo a decisão de 30/11/2026: bloco sem a linha do dono é respondido, com aviso. Quem não deixa passar é
  o gate. Por isso dono, responsável e data podem ficar vazios na tabela `resposta`, e só nela.
- Contexto e dono que mudam a resposta (unidade, vendedor), destaque e dado pessoal não entram agora: os dois primeiros
  são do D5, e o cache é do D9. Cada um entra por migração nova, se for preciso.

## No serviço

Nada muda até o D12. O leitor de hoje aceita a linha nova, mas não separa o responsável nem a validade. Lá, as colunas
novas entram no índice da busca que já existe, por migração, e não numa segunda tabela com o mesmo texto.
