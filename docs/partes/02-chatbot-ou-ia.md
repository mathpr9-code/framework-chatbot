> Parte do [Framework Chatbot](https://github.com/mathpr9-code/framework-chatbot). Gerada do `FRAMEWORK.md`, o documento único: edite lá, não aqui.

## 2. Chatbot ou IA — a escolha e o limite

O chatbot conversa, entende o que o cliente quer, tira dúvidas com o que está escrito nas informações do negócio, coleta os dados certos e entrega para a pessoa certa. Ele não age no mundo: não consulta, não agenda, não calcula, não promete. Esse é o limite, e é a Etapa 0 que decide de que lado o cliente fica.

### 2.1 Teste de escolha (passo 0.1 da Etapa 0)

Uma resposta "sim" em qualquer linha manda o cliente para o **framework de IA**. Todas "não": é chatbot.

| # | Pergunta | Se "sim" |
|---|---|---|
| 1 | O atendimento precisa **consultar ou gravar** em sistema do cliente (agenda, ERP, CRM, estoque, boleto, status de pedido)? | IA: precisa de Investigar com fonte ou de ação |
| 2 | A resposta depende **do cliente que está falando** (o pedido dele, o saldo, a consulta marcada)? | IA |
| 3 | O atendimento tem um **processo com etapas e confirmação** (agendar, alterar, cancelar, negociar)? | IA |
| 4 | A IA precisa **decidir com regra de negócio** além de "qual setor atende e quais dados pedir" (elegibilidade, preço calculado, desconto, prazo)? | IA |
| 5 | As informações do negócio **não cabem** no formato e no tamanho da seção 10 (mais de 15 mil tokens, dezenas de documentos, catálogo que muda toda hora, regra que muda toda semana)? Catálogo pequeno e estável cabe no chatbot | IA: precisa de recuperação sobre fontes maiores ou vivas |
| 6 | O chatbot precisa **mandar mensagem primeiro** (follow-up, lembrete, campanha)? | IA proativa |
| 7 | Há **dado sensível** (saúde, financeiro) que precisa ser interpretado, e não só coletado e entregue? | IA, classe de risco moderada ou alta |
| 8 | O cliente espera que a IA **resolva sozinha** a maior parte dos casos, e não só prepare a passagem para a equipe? | IA |

O resultado fica escrito em `clientes/<slug>/PRODUCT.md`, com a resposta de cada linha. Cliente que começa no chatbot e passa a responder "sim" em alguma linha depois do go-live é candidato a migrar (seção 14).

**Classe de risco.** Pela tabela do framework de IA, o chatbot é sempre classe **baixa**: até duas etapas com LLM, só leitura e transferência, nenhuma integração além da Desk, autonomia N0 a N1. A única linha que sobe é o dado pessoal comum (CPF, telefone, e-mail): o chatbot coleta, e o controle é fixo na máquina (máscara em registro, log e narrador; o valor inteiro só vai para o campo e a nota da Desk). Se a ficha do cliente der moderada ou alta em qualquer outra linha, é IA.

### 2.2 O que vem do framework de IA, peça por peça

| Peça do framework de IA | No chatbot | Por quê |
|---|---|---|
| Etapa 0 obrigatória, com gate | **Entra**, reduzida (seção 12) | Sem desenho e sem limite de responsabilidade, o chatbot vira promessa que a equipe não cumpre |
| Quadro da arquitetura em Excalidraw | **Entra**: template com as peças já escolhidas; por cliente preenche-se a faixa do cliente e o que é ligado ou desligado | As peças do chatbot são fixas; o quadro mostra ao cliente e à equipe o que ele faz e o que não faz |
| Desenho do fluxo, post-it por bloco e README em `docs/blocks/` | **Entra igual** | O fluxo é o mesmo para todos; o README de cada bloco é o que o agente de código lê antes de mexer |
| Entrada padrão (6 passos, mídia M2/M3, buffer B3, trava) | **Entra igual** (seção 6) | É o mesmo fluxo de entrada para IA e chatbot |
| Carregar Contexto (envelope de 8 blocos) | **Entra reduzido**: dado pendente, estado confirmado, histórico recente, informações do negócio, contexto operacional (horário calculado pelo código), lista fechada do turno (seção 8.3) | Não há resumo de janela (conversa curta) nem perfil de domínio separado (as informações do negócio cumprem esse papel) |
| Turno como par (pergunta aberta gravada com a fala) | **Entra**, obrigatório (O12) | "Sim", "o primeiro", "ok" só fazem sentido junto da pergunta. A pergunta aberta é coluna do estado (seção 8) e as respostas curtas são lidas por regra (seção 8.2) |
| Máquina de estado em código; LLM só lê e redige | **Entra**: é o centro do chatbot. Posições e tabela de transições fixas, iguais para todos os clientes (seções 8 e 8.1) | Mesma regra de ouro. Por cliente muda só a tabela de respostas e a ordem dos dados (Etapa 0, passo 0.5) |
| Registro do turno e replay | **Entra** (já existe) | Todo erro precisa ser reexecutado com o mesmo contexto |
| Suíte de erros antes de toda publicação | **Entra** (já existe) | Todo erro vira caso |
| Core e persona separados | **Entra** (seção 11) | Trocar o tom nunca pode mudar uma transferência |
| Construção conversacional (10 etapas, guia de voz, banco de falas, rubrica) | **Entra reduzida**: nome da IA, tom, quatro mensagens fixas e o prompt de comportamento; os diálogos de amostra são o teste de mesa aprovado pelo cliente | O chatbot fala pouco e sempre a partir de um movimento decidido |
| Roteiro de descoberta A a F | **Entra reduzido** (seção 12.3) | Mesmas seis dimensões, com as perguntas que importam para um cliente pequeno |
| Mapa de dados | **Entra reduzido**: uma fonte só, as informações do negócio, com dono, responsável, data e validade; e o que se coleta em cada assunto (seção 10.2) | Não há sistema para consultar |
| Leitura de 50 a 100 conversas reais | **Opcional**: ler de 10 a 20 se houver; não bloqueia o gate | Cliente pequeno nem sempre tem histórico |
| Gold set, evals, juiz, simulação, A/B | **Entra, reduzido** (seções 4.4 e 11.2): o gold set do chatbot são os casos da suíte (teste de mesa) e as perguntas-ouro da busca; as evals são a rodada de conversa e a medição da busca, conferidas por código e pela régua de tom. Juiz LLM só na redação, em amostra e calibrado contra nota humana (seção 8.7). **Não entra:** simulação de cliente e A/B por cliente | O chatbot é pequeno o bastante para a prova ser determinística; o que o modelo aprende do cliente vem das conversas de referência, sem treinar |
| Catálogo de peças e comparação de duas peças por coluna | **Não entra** por cliente | As peças são do serviço, iguais para todos. Mudar peça é mudança do framework, medida e registrada em ADR do serviço |
| Modelos por papel e combinações por tipo de fluxo | **Entra**, por cliente (seção 4.2) | Os dois modelos de texto do framework (Claude Haiku 5.5 e Gemini 3.5 Flash-Lite): o de cada papel é escolhido para o cliente entre os dois, medido com os casos dele e registrado na configuração |
| ADR por escolha | **Só no serviço** | Por cliente não há escolha de peça |
| Recuperação (RAG) | **Entra, só sobre as informações do negócio** (seção 10.1): busca híbrida com reranker, igual para todos | Com a busca, o Investigar escolhe, em código, entre poucos candidatos; o chatbot aguenta até 15 mil tokens de informações |
| Investigar com API ou banco do cliente | **Não entra** | Se precisar, é IA (linha 1 do teste) |
| Ações em sistema e ferramentas | **Não entra** | Se precisar, é IA |
| Ficha de gatilhos | **Só mensagem recebida** | Proativo é IA |
| Calendário operacional | **Entra pelo setor da Desk** (horário do setor) | Feriados ainda pendentes |
| Observabilidade | **Entra igual para todos**: Langfuse Cloud (O18; plano conforme o volume) e o registro do turno | Sem ele não dá para abrir a conversa nem medir |
| Rollout shadow e canary | **Reduzido**: teste de mesa na base de teste (conta de teste do helpdesk), depois piloto de uma semana com revisão diária das transferências | Volume pequeno |
| Matriz de segurança A a J e casos SEC | **Reduzida** ao que o chatbot toca: segredos no dotenvx, token de serviço, dado mascarado, injeção de prompt sem efeito (o LLM não executa nada), duplicata e concorrência, mais os obrigatórios O8 (manipulação e vazamento de prompt), O9 (consumo) e O10 (retenção) | Sem ferramentas, a superfície é pequena, mas vazamento de prompt e consumo valem para qualquer LLM |
| Skills do Matt Pocock, `CLAUDE.md`, plano e handoff | **Entra no repositório do serviço** (já existe); por cliente não há repositório novo | Um serviço para todos |

