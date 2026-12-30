# Prompt de descoberta (passo 0.3 da Etapa 0)

Cole no agente de código com o material do cliente. Ele faz uma pergunta por vez (skill `/grill-me`), classifica cada resposta e escreve o `PRODUCT.md` do cliente. Origem: `FRAMEWORK.md`, seção 12.3.

```txt
Conduza a descoberta de um chatbot (porte P) para o cliente <nome>, seguindo a seção 12.3
do Framework Chatbot (docs/framework/12-etapa-0.md). Use /grill-me: uma pergunta por vez, até cada uma fechar.
Classifique cada resposta como observada (vi no material), informada (o cliente disse),
hipótese (deduzi) ou pendente (ninguém sabe ainda). Não preencha lacuna com suposição.

Cubra, nesta ordem:

A. Negócio e tamanho
- O que a empresa faz, em uma frase?
- Tamanho da operação: quantas pessoas atendem no WhatsApp, quantos setores, quantas
  conversas por dia, horário de atendimento de cada setor.
- O que mais toma tempo da equipe hoje no WhatsApp?
- O que o cliente espera do chatbot? Qual problema ele resolve?
- Budget: quanto pode gastar com o chatbot por mês (ou por conversa)? É o limite para o arquiteto escolher os modelos (seção 4.2).
- Conexão do WhatsApp: API oficial da Meta ou API de espelhamento? Se for oficial, a equipe responde no fim de semana? Há template aprovado para retomar depois de 24 h? (O4, seção 4.3)
- Quando uma conversa parada deve recomeçar do zero? (O11, seção 4.3)
- A empresa é de setor regulado pelo governo federal (telefonia, banco, energia, água, saneamento, aérea, plano de saúde)? (obrigatório O2)

B. Público
- Quem escreve (consumidor, empresa, paciente, aluno)? Como escreve?
- Manda áudio? Manda foto ou documento? O que costuma vir em imagem?

C. Atendimento
- Quais são os assuntos que chegam (os 5 a 10 mais comuns)?
- Para cada assunto: qual setor atende e que dados a equipe sempre pede antes?
- Quais desses dados já existem como campo personalizado na Desk?
- O que acontece fora do horário hoje?

D. Informações do negócio
- Onde está a informação que a equipe usa para responder (site, catálogo, PDF, cabeça)?
- O que o chatbot pode responder sozinho? O que ele NUNCA deve responder (preço, prazo,
  promoção, diagnóstico)?
- Quem atualiza essas informações e de quanto em quanto tempo?

E. Riscos e limites
- O que não pode dar errado de jeito nenhum?
- Reclamação, cancelamento, cobrança: como a equipe quer receber?
- Algum dado sensível passa pelo WhatsApp?
- O cliente exige prazo de guarda dos dados da conversa menor que o padrão do serviço? (obrigatório O10)
- O cliente pode fornecer de 10 a 30 conversas reais do atendimento (anonimizadas) para servirem de referência de tom e de perguntas? (seção 11.2)

F. Sucesso
- Como o cliente vai saber que funcionou? Proponha três indicadores medíveis
  (ex.: conversas que chegam ao setor com os dados completos; tempo até o primeiro
  atendimento humano; dúvidas resolvidas sem humano).

Ao final:
1. Rode o teste de escolha Chatbot × IA (seção 2.1) com as respostas. Se der IA, pare e diga
   qual linha e por quê.
2. Escreva clientes/<slug>/PRODUCT.md com: escolha (cada linha do teste), entendimento,
   conexão (API oficial ou não, template de retomada), setor regulado (sim ou não), budget, tamanho da operação, objetivo, assuntos e setores, o que o chatbot responde e o que não
   responde, indicadores, pendências com responsável.
3. Liste as perguntas que ficaram sem resposta.
```
