# Pendências

O que está em aberto no Framework Chatbot, com responsável.

- **CI das travas** (Matheus): o `travas.yml` é modelo, em `modelos/execucao/.github/workflows/`, e roda no projeto
  que o copia. Este repositório não tem CI próprio, então a prova "CI verde" da regra 16 fica para o primeiro
  projeto que instalar o modelo novo.
- **Chatbots já abertos** (Matheus): o `mp-chatbot-service` recebe a regra 16 e o gerenciamento por assuntos pelo
  prompt da página "Reorganizar as instruções de um projeto de chatbot", como passos próprios no plano ativo, depois
  do que já está em execução. Nenhum chatbot em produção muda antes de testado e auditado.
- **Passos do `mp-chatbot-service`** (Matheus): o prompt da página "Reorganizar as instruções de um projeto de chatbot" já leva tudo da 2.14, como
  passos E1 a E7 (validade, auditoria no deploy, responder com o que tem, replay em lote, classificação pelo reranker, medição da escolha, cache).
  Até ele ser colado e cada passo ter o `autorizo`, o serviço não muda: `Vale até` não tira a resposta do ar e o deploy é o de hoje.
- **Medição da escolha em código** (cada projeto): os 97,1% da busca foram medidos com o extrator escolhendo. Com o Investigar escolhendo, medir de novo
  antes de produção.
