# <Cliente> — Gate da Etapa 0

Checklist da seção 12.7 do `FRAMEWORK.md`. Assinado por: <nome> em <data>.

- [ ] Teste de escolha respondido linha a linha; resultado: chatbot
- [ ] `PRODUCT.md` com entendimento, tamanho da operação, objetivo, o que responde e o que não responde, indicadores
- [ ] `responsabilidades.md` aprovado pelo cliente
- [ ] `campo-prompt.txt` com assuntos, setores, dados (IDs conferidos), informações do negócio com dono, responsável e data em cada bloco, persona
- [ ] Core e persona separados: nenhuma regra no `### PROMPT`
- [ ] Quadro do cliente preenchido e no Git
- [ ] Modelo de cada papel escolhido pelo arquiteto, com versão e reserva, aprovado na prova com os casos do cliente e dentro do budget
- [ ] Fluxo padrão confirmado e `parametros.md` preenchido
- [ ] Teste de mesa com sete conversas no mínimo, verde na suíte e aprovado pelo cliente
- [ ] Teste de alcance sem problema (`python -m app.base clientes/<slug>`, seção 10.2) e `respostas.yaml` aprovado pelo cliente; toda pergunta do teste de mesa tem entrada ou cai em "não tenho essa informação" e transfere
- [ ] Teste de mesa anotado com posição antes e depois e evento aceito ou recusado em cada turno; nenhum turno fora da tabela de transições
- [ ] Casos TUR-001 a TUR-008 verdes na versão do serviço
- [ ] Medição registrada em `medicoes/<data>/` para cada papel, com critério escrito antes (seção 4.4)
- [ ] Conversas de referência anonimizadas e `padrao-de-tom.md` preenchido; evals E1 a E4 aprovadas, inclusive a leitura humana cega (seção 11.2)
- [ ] Nenhuma frase pronta no payload nem nos exemplos; variáveis resolvidas antes do narrador (seção 7.1)
- [ ] Obrigatórios O1 a O16 verdes na versão do serviço
- [ ] Decisões do cliente tomadas no quadro e registradas (seção 4.3): conexão e janela, fora do horário, expiração do estado, mídia, buffer, setor regulado, guarda dos dados
- [ ] Prazo de guarda dos dados combinado (O10)
- [ ] Segredos fora do Git; nenhum dado pessoal real nos arquivos
- [ ] Pendências com responsável
- [ ] Auditoria aprovada no commit que vai subir (`python scripts/auditar.py`, seção 15.3)
- [ ] Plano de go-live: conta de teste, piloto de uma semana com revisão diária

## Onde a sessão parou
