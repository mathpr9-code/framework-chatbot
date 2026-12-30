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
- **Gate do modelo de cliente** (D10): `modelos/cliente/gate-0.md` ficou atrás da seção 12.7 (diz sete conversas, TUR-001 a TUR-008 e
  O1 a O16). Alinhar na releitura do D10.
- **Auditoria no serviço** (D12): `deploy/compose.sh` do `mp-chatbot-service` passa a começar por `auditar.py --conferir`. Até lá, o
  deploy de hoje não muda.
- **Ambiente e versões do serviço** (D12): o `requirements.txt` do `mp-chatbot-service` está sem versão fixa (`>=`), e o CLAUDE.md dele
  traz comandos em PowerShell. O prompt fixa as versões com a suíte antes e depois e passa os comandos para o WSL.
- **Cache no serviço** (D12): primeiro o registro do turno grava a chave e o custo, com o cache desligado; ligar é decisão do Matheus, com
  o número na mão. Hoje o narrador do serviço recebe a conversa; tirá-la dos turnos com chave é mudança de prompt, com rodada antes e depois.
