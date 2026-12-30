# <Cliente> — Gate da Etapa 0

Checklist da seção 12.7 do `FRAMEWORK.md`, item por item. Assinado por: <nome> em <data>.

- [ ] Teste de escolha respondido linha a linha; resultado: chatbot
- [ ] `PRODUCT.md` com entendimento, tamanho da operação, objetivo, o que responde e o que não responde, indicadores
- [ ] `responsabilidades.md` aprovado pelo cliente
- [ ] `campo-prompt.txt` com assuntos, setores, dados (IDs de campo e de opção conferidos na Desk), informações do negócio com dono, responsável e data em cada bloco, persona
- [ ] Core e persona separados: nenhuma regra no `### PROMPT`
- [ ] Quadro do cliente preenchido e no Git (`clientes/<slug>/canvas-chatbot.excalidraw.json`)
- [ ] Modelo de cada papel escolhido pelo arquiteto, com versão e reserva, aprovado na prova com os casos do cliente (100% JSON, 100% movimento, custo dentro do budget) e registrado (seção 4.2)
- [ ] Fluxo padrão confirmado e `parametros.md` preenchido; nenhum bloco novo sem README aprovado
- [ ] Teste de mesa com oito conversas no mínimo, verde na suíte e aprovado pelo cliente
- [ ] Teste de alcance sem problema (`python -m app.base clientes/<slug>`, seção 10.2) e tabela de respostas (`respostas.yaml`) aprovada pelo cliente; toda pergunta do teste de mesa tem entrada ou cai em "não tenho essa informação" e transfere
- [ ] Informações do negócio no formato da seção 10 (catálogo em linhas com `|`) e no tamanho recomendado (até 10 mil tokens; nunca acima de 15 mil)
- [ ] Busca medida com as perguntas-ouro do cliente: pelo menos 90% de acerto nas perguntas com resposta e no máximo 1% de erro perigoso (seção 10.1)
- [ ] Medição registrada em `medicoes/<data>/` para cada papel (extrator, narrador, busca), com critério escrito antes, comando e resultado (seção 4.4)
- [ ] Conversas de referência anonimizadas e `padrao-de-tom.md` preenchido; evals E1 a E4 aprovadas, inclusive a leitura humana cega e o teste de generalização do tom (seção 11.2)
- [ ] Piso de hospitalidade (seção 11.3): portões G1 a G5 verdes e regras de forma conferidas em código nas falas do teste de mesa; rubrica de doze critérios na média do alvo; boas-vindas sem "como posso ajudar?" fixo, encerramento com a porta aberta; os pontos em aberto do porte P decididos e registrados no projeto do cliente
- [ ] Nenhuma frase pronta no payload nem nos exemplos: orientação da máquina conferida (seção 7.1), variáveis resolvidas antes do narrador
- [ ] Teste de mesa anotado com a agenda antes e depois, a ligação de cada trecho (âncora ou marca) e a guarda de cada turno; nenhum turno fora da tabela de transições
- [ ] Pacote do cliente: todo assunto com termos (seção 4.1.1), nenhum termo genérico nem repetido; nas mensagens do teste de mesa, a ligação do assunto sai com âncora; toda pergunta da fala vem do catálogo (8.5)
- [ ] Langfuse Cloud do cliente (O18): sessão, trace, observações por etapa, `agente_id` e os oito scores vistos num turno do teste fumaça; prompts por rótulo `production` com reserva no repositório
- [ ] Casos TUR-001 a TUR-010 e CB-001 a CB-041 verdes na versão do serviço (seção 5.1)
- [ ] Verificador de entrada e de saída de cada LLM conferido com os casos do cliente; nenhum campo de julgamento ou decisão no schema do extrator (seção 3.2, O17)
- [ ] Obrigatórios O1 a O18 verdes na versão do serviço que vai atender o cliente (seção 3.1)
- [ ] Decisões de julgamento por sinais em três faixas, com limiares calibrados nos conjuntos-ouro e o caminho seguro de cada campo; estabilidade de pelo menos 99% em cinco passagens (seção 3.3)
- [ ] Execução com CLAUDE.md curto, plano ativo e travas T1 a T5 instaladas e provadas; auditoria aprovada no commit que vai subir (`python scripts/auditar.py`) e o passo de go-live no estado `autorizado` (seção 15)
- [ ] Decisões do cliente tomadas no quadro e registradas (seção 4.3): conexão e janela, fora do horário, expiração do estado, mídia, buffer, setor regulado, guarda dos dados
- [ ] Prazo de guarda dos dados combinado com o cliente (O10)
- [ ] Segredos e credenciais fora do Git (dotenvx), sem dado pessoal real nos arquivos do cliente
- [ ] Pendências com responsável
- [ ] Plano de go-live: base de teste, piloto de uma semana com revisão diária das transferências

## Onde a sessão parou
