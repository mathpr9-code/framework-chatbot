# Pendências

O que está em aberto no Framework Chatbot, com responsável.

- **CI das travas** (Matheus): o `travas.yml` é modelo, em `modelos/execucao/.github/workflows/`, e roda no projeto
  que o copia. Este repositório não tem CI próprio, então a prova "CI verde" da regra 16 fica para o primeiro
  projeto que instalar o modelo novo.
- **Chatbots já abertos** (Matheus): o `mp-chatbot-service` recebe a regra 16 e o gerenciamento por assuntos pelo
  prompt da página "Reorganizar as instruções de um projeto de chatbot", como passos próprios no plano ativo, depois
  do que já está em execução. Nenhum chatbot em produção muda antes de testado e auditado.
- **Validade e responsável no serviço** (D12): até lá, `Vale até` não tira a resposta do ar no `mp-chatbot-service`.
- **Replay no serviço** (D12): o `mp-chatbot-service` já tem um `scripts/replay.py`, que refaz um turno pelo id. O de lote entra
  ao lado dele, com outro nome ou como opção, sem apagar o que existe.
