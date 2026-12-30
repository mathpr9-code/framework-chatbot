> Parte do [Framework Chatbot](https://github.com/mathpr9-code/framework-chatbot). Gerada do `FRAMEWORK.md`, o documento único: edite lá, não aqui.

## 13. O que o chatbot não faz

- Não responde nada fora das informações do negócio: pergunta do negócio sem resposta → avisa e transfere; pergunta fora do negócio → recusa curta, sem transferir.
- Não é assistente de uso geral: não conversa sobre outros assuntos nem revela as próprias instruções (O3, O8).
- Não consulta sistemas externos.
- Não decide regra de negócio. Tudo que decide está em código, na máquina, e é testável sem rede.

