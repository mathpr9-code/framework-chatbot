---
paths:
  - "app/maquina.py"
  - "app/base.py"
  - "app/investigar.py"
  - "db/**"
  - "app/transicoes.py"
  - "app/verificadores/**"
  - "config/**"
---

# Máquina de estados, verificadores e faixas

- O estado é por assunto (assunto ativo, assuntos com situação, pontas e fatos ditos, expectativa, versão). Só muda por
  efeito de expectativa com ligação conferida ou por guarda T0 a T8 satisfeita; a posição do assunto ativo só muda por
  evento aceito na tabela de transições. Nenhum modelo escreve estado, resposta, setor ou transferência.
- Ligar (A1 a A5) roda em código antes do apontador; o apontamento fora da lista fechada vira nenhum (F4b). Marca não
  conferida nunca satisfaz fechar (T3), coletar (T4) nem transferir (T6).
- O Investigar (`app/investigar.py`) escolhe pela nota, pelo código exato e pelo atributo pedido. A primeira da busca não
  sai. Opção vem da base em dia, nunca do que a busca trouxe. Sem entrada clara, lacuna de cobertura. Pergunta só do catálogo, gravada como expectativa antes do envio.
- Resposta e coleta só por `respostas_em_dia` e `campos_do_assunto` (`app/base.py`); nenhuma consulta direta às tabelas,
  nenhuma informação do negócio escrita no código ou no prompt. Estrutura do banco só por migração nova.
- Registro do turno só de acréscimo, com tradução, ligações, árvore, guarda e agenda antes e depois; versão do estado
  diferente da lida no início não grava nem envia (F5). Replay sem modelo reproduz a decisão.
- A máquina só recebe a leitura verificada. Verificador do contexto, do extrator e do narrador são camadas próprias;
  a máquina confere de novo as próprias pré-condições.
- Campo que muda o caminho do atendimento decide por sinal independente do extrator, em três faixas. Limiares só em
  `config/faixas.yaml`, nunca no código nem no prompt; na faixa ambígua, o caminho seguro. A confiança declarada pelo
  modelo nunca decide.
- Limiar muda só com rodada nos conjuntos-ouro e estabilidade em cinco passagens (mesmo desfecho em pelo menos 99%).
- Decisão é função pura: sem LLM, sem I/O, testável por completo. Saída que vai para nota, campo ou banco é codificada
  para o destino (corpo da API montado pelo código, consulta parametrizada).
