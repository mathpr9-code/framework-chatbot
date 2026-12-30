# Responder com o que tem

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro (`autorizo D5`, 16h57)
**Origem:** MP-AI, decisões de 30/12/2026 `investigar-responde-com-o-que-tem`, `itens-principais-terceira-repeticao-e-alerta`
e `esclarecer-para-contexto-que-muda-a-resposta`, que valem para IA e chatbot.

## Decisão

1. **Falta parte da resposta:** o chatbot diz o que tem, nomeia o que falta e passa para a equipe.
2. **Pergunta de opção** só quando a resposta muda com algo que o cliente não disse. As opções vêm da base em dia, uma
   pergunta por vez.
3. **Pedido amplo** é respondido, com até três itens, sem lista de opções.
4. **Pergunta repetida:** segunda vez, explicada de outro jeito, com "ficou alguma dúvida?"; terceira, transfere.

**Substitui:** "não repete" (seção 8.4, 28/12/2026), "mesma entrada já respondida no turno anterior: transfere" (seções 8.1,
9 e 10, 03/12/2026) e "duas entradas parecidas: pergunta qual das duas" (seções 3.3, 5.1, 8.4 e 10.1, 28/12/2026).

## Como ficou no porte P

- **Passar para a equipe** segue a regra que já existia (seção 9, regra 3): havendo algo respondido, pergunta "posso
  transferir você?"; não havendo nada a dizer, avisa e transfere no turno. A guarda T6 passou a dizer isso; antes ela
  só citava o aceite, e a regra 3 já transferia sem ele.
- **O que muda a resposta** se escreve entre parênteses no fim do título: `## Horário (Centro)`. Não há campo novo no
  campo de prompt nem coluna nova no banco: sai do título.
- **O atributo pedido** (preço, prazo, horário, endereço, telefone, garantia, pagamento) é reconhecido em código, por uma
  lista igual para todos os clientes. Atributo fora da lista não vira "falta": a entrada é respondida inteira.
- **Repetida** é a mesma pergunta com a mesma resposta, sem contar o jeito de pedir. Paráfrase que o código não reconhece é
  respondida de novo, como pergunta nova.

## No serviço

O código e o prompt do narrador mudam no D12, com rodada antes e depois.
