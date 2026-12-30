# Pendências

O que está em aberto no Framework Chatbot, com responsável.

- **CI das travas** (Matheus): o `travas.yml` é modelo, em `modelos/execucao/.github/workflows/`, e roda no projeto
  que o copia. Este repositório não tem CI próprio, então a prova "CI verde" da regra 16 fica para o primeiro
  projeto que instalar o modelo novo.
- **Chatbots já abertos** (Matheus): o `mp-chatbot-service` recebe a regra 16 e o gerenciamento por assuntos pelo
  prompt da página "Reorganizar as instruções de um projeto de chatbot", como passos próprios no plano ativo, depois
  do que já está em execução. Nenhum chatbot em produção muda antes de testado e auditado.
- **Conversas reais** (Matheus): o D6 e a medição do D9 precisam de uma exportação de conversas, anonimizada. Não há
  nenhuma nos repositórios.
- **Validade e responsável no serviço** (D12): até lá, `Vale até` não tira a resposta do ar no `mp-chatbot-service`.
