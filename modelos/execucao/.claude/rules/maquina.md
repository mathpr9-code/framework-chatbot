---
paths:
  - "app/maquina.py"
  - "app/transicoes.py"
  - "app/verificadores/**"
  - "config/**"
---

# Máquina de estados, verificadores e faixas

- A posição só muda por evento aceito na tabela de transições; evento fora dela é recusado e registrado. Nenhum modelo
  escreve posição, resposta, setor ou transferência.
- A máquina só recebe a leitura verificada. Verificador do contexto, do extrator e do narrador são camadas próprias;
  a máquina confere de novo as próprias pré-condições.
- Campo que muda o caminho do atendimento decide por sinal independente do extrator, em três faixas. Limiares só em
  `config/faixas.yaml`, nunca no código nem no prompt; na faixa ambígua, o caminho seguro. A confiança declarada pelo
  modelo nunca decide.
- Limiar muda só com rodada nos conjuntos-ouro e estabilidade em cinco passagens (mesmo desfecho em pelo menos 99%).
- Decisão é função pura: sem LLM, sem I/O, testável por completo. Saída que vai para nota, campo ou banco é codificada
  para o destino (corpo da API montado pelo código, consulta parametrizada).
