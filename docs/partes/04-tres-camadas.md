> Parte do [Framework Chatbot](https://github.com/mathpr9-code/framework-chatbot). Gerada do `FRAMEWORK.md`, o documento único: edite lá, não aqui.

## 4. As três camadas

| Camada | O que é | Onde mora |
|---|---|---|
| **Configuração** | Nome da IA, mensagens, prompt de comportamento, informações do negócio (FAQ), campos personalizados que a IA preenche, setores e usuários para transferência | Tela "Criar ChatBot" da Desk → banco da Desk → n8n (banco do helpdesk) → serviço |
| **Máquina** | Decide o movimento de cada turno, valida dados, monta o payload para a IA, devolve ao n8n os IDs de campo, opção e setor | Este serviço (Python) |
| **Prompt** | Só como a IA fala. Recebe o payload e redige uma mensagem | Template fixo no serviço (`app/prompts/`) + prompt do cliente encaixado |

O prompt nunca vê ID nem decide setor ou horário. Quem sabe disso é a máquina. A IA vê nomes e recebe, a cada turno, um payload padronizado.

### 4.1 Tudo são assuntos (decisão de 27/11/2026)

A mesma máquina atende nichos diferentes: uma escola com 5 assuntos sem dado nenhum, uma distribuidora que pede CNPJ, uma clínica que pede CPF e data. Por isso o centro da configuração é o **assunto**:

- **Assunto** = o que o cliente quer (ex.: "Orçamento" ou "Máquina com defeito"). Cada assunto aponta para **um setor** e lista os **dados** que exige.
- **Dado** = uma informação de atendimento do **catálogo fixo da máquina**: CNPJ, CPF, nome, telefone, e-mail, CEP, data, pedido, texto. Cada dado do catálogo tem validação e máscara próprias, iguais para todos os clientes. Campos de opção da Desk também contam como dado.
- **Destino do dado:** se existe campo personalizado ligado a ele, vai para o campo e para a nota; se não existe, vai só para a nota interna.
- **Privacidade:** o dado aparece inteiro só na nota e no campo da Desk; em registro, log e erro ele é sempre mascarado.
- **Campo classificado pela conversa** (`ID | classificar` em `### CAMPOS`, 03/12/2026): campo de opção, de contexto ticket, que **não se pergunta**. O código compara cada trecho da mensagem (dúvida, problema, pedido de serviço) com as opções do campo, pelo reranker, nas três faixas (seção 3.3); na faixa ambígua, o campo fica vazio; a máquina grava o primeiro preenchimento (o seguinte só entra com o campo vazio) e manda com a transferência ou o encerramento. Nada muda no fluxo da conversa.
- **Campo marcado pelo assunto** (`| marcar: <campo> = <opção>` em `### ASSUNTOS`, 03/12/2026): ao identificar o assunto, a máquina grava a opção, sem LLM. Campo de **contato** (contexto lido do banco) grava sem `ticketId`; a regra geral é campo de ticket.
- **Um nó por campo** (03/12/2026): até 5 campos, de qualquer tipo; o nó do n8n é a posição em `### CAMPOS`, e o formato (JSON ou multipart) vem pronto da máquina.
- O setor vem só da tabela assunto → setor; o extrator não escolhe setor. Com mais de um setor, `### ASSUNTOS` é obrigatório. Com um setor só, sem assuntos, a máquina pede todos os campos e transfere para ele.
- **Termos do assunto** (`| termos: …` em `### ASSUNTOS`, 28/12/2026): as palavras com que o cliente fala daquele assunto. É por elas que o código liga a mensagem ao assunto com prova (seção 8.3, regra A1). Assunto sem termos só é reconhecido pelo apontador, como marca não conferida, e então o chatbot confirma com o cliente antes de pedir dado ou transferir. Como escrever: seção 4.1.1.

#### 4.1.1 Termos do assunto: como o implantador escreve (decisão de 28/12/2026)

**Para que servem.** O código não entende português; ele reconhece palavras que alguém escreveu antes. Quando o cliente manda "meu boleto venceu, preciso pagar", o código só sabe que é o assunto "Segunda via do boleto" se a linha do assunto disser que "boleto" é uma palavra dele. Com a palavra, a ligação é **conferida**: o chatbot pode pedir o CPF e transferir para o Financeiro. Sem a palavra, quem palpita o assunto é o modelo, e palpite sem prova não transfere nem fecha nada: o chatbot precisa perguntar "é sobre a segunda via do boleto?" e esperar o "sim" antes de seguir. Os termos são o que deixa o chatbot rápido e seguro ao mesmo tempo.

**Formato.** Na linha do assunto, entre o setor e o `pedir:`:

```txt
### ASSUNTOS
Segunda via do boleto → Financeiro | termos: boleto, segunda via, 2ª via, fatura, código de barras | pedir: CPF
Cancelamento → Financeiro | termos: cancelar, cancelamento, encerrar contrato, desistir | abertura: reclamacao
Máquina com defeito → Suporte | termos: parou, não liga, defeito, quebrou, travando, com erro | pedir: 64002101
Orçamento → Comercial | termos: orçamento, cotação, preço, quanto custa, comprar, revender
```

**Como escolher os termos, passo a passo:**

1. **Comece pelas conversas reais do cliente** (as mesmas da seção 11.2, anonimizadas). Para cada assunto, separe de 10 a 20 mensagens em que o cliente pediu aquilo e sublinhe as palavras que mostram o assunto. Essas palavras são os termos. Sem conversas reais, pergunte à equipe do cliente: "como o seu cliente pede isso no WhatsApp?"
2. **Escreva como o cliente escreve, não como a empresa chama.** A empresa diz "emissão de segunda via de documento de cobrança"; o cliente diz "boleto", "2ª via", "fatura". Inclua abreviações e o jeito curto ("2 via", "orc"). Acento e maiúscula não importam: o código compara sem acento e em minúsculas.
3. **De 3 a 10 termos por assunto.** Menos que 3 deixa passar muita mensagem; mais que 10 costuma trazer palavra genérica.
4. **Nada de palavra genérica.** "ajuda", "dúvida", "problema", "informação", "atendimento", "oi" aparecem em qualquer assunto e ligariam a mensagem ao assunto errado. Se a palavra serve para dois assuntos, ela não é termo de nenhum.
5. **O mesmo termo não pode estar em dois assuntos.** Se "cancelar" vale para "Cancelamento do plano" e para "Cancelar pedido", use a expressão inteira ("cancelar plano", "cancelar pedido") em cada um. O parser recusa a configuração (422) quando um termo se repete.
6. **Expressões com mais de uma palavra valem inteiras.** "segunda via" só liga quando as duas palavras vêm juntas, nessa ordem.
7. **Não use o que é dado.** CPF, número de pedido, nome de produto do catálogo e código não são termos: dado vem pelo parser (seção 8.2) e produto vem da busca (seção 10.1).
8. **Confira no teste de mesa.** Para cada assunto, escreva 5 mensagens do jeito do público do cliente e veja, no registro do turno, se a ligação saiu com âncora (`A1`, com o termo) ou como marca não conferida. Marca não conferida em mensagem comum quer dizer que falta termo: acrescente. Ligação no assunto errado quer dizer termo genérico ou repetido: tire.
9. **Depois do go-live, os termos crescem pelo registro.** Toda marca não conferida que o cliente confirmou no turno seguinte vai para a fila de revisão com o trecho; aprovada, a palavra entra nos termos do assunto (seção 11.2.5). A taxa de marcas não conferidas por turno é medida no Langfuse (score `marca_nao_conferida`): alta, os termos estão incompletos.

**O que não se escreve por cliente.** As perguntas que o chatbot faz ("posso ajudar em algo mais?", "posso transferir você?", a confirmação dos dados) e as respostas curtas aceitas para cada uma ("sim", "pode", "só isso", "não") são do **catálogo de perguntas do framework**, iguais para todos (seção 8.5). O cliente só acrescenta formas próprias do público dele ("bora", "fechou"), no passo 0.5, e elas valem só para o tipo de pergunta em que foram vistas.

**Erros comuns.** Termo genérico ("preciso de ajuda" ligando a Suporte); termo do nome interno ("2ª via de título") que nenhum cliente escreve; o mesmo termo em dois assuntos; produto do catálogo como termo; assunto sem nenhum termo (funciona, mas confirma tudo com o cliente e fica lento).

Formato no campo de prompt: `docs/contratos/campo-prompt.md` (`### ASSUNTOS`, `### FORA DO HORARIO`, "Dados e máscara").

### 4.2 Modelos por papel: a dupla de texto e a escolha por cliente (revisto em 09/12/2026)

Nada é chumbado: o framework fixa o **papel** e o **contrato** de cada etapa com LLM, e o modelo de cada papel sai da medição. Desde 09/12/2026, alinhado ao framework de IA (decisão "Dois modelos de texto"), os modelos de texto são **dois**: o **Claude Haiku 5.5** (Anthropic) e o **Gemini 3.5 Flash-Lite** (Google). Cada papel escolhe entre os dois no mesmo conjunto de casos; o outro fica como **candidato e reserva testada**. A OpenAI sai dos modelos de texto e fica só onde já está medida: transcrição de áudio e, como candidato, embedding. Modelo fora da dupla só entra com decisão do arquiteto registrada, material no padrão da página de Skills e rodada medida.

| Papel | O que o contrato exige do modelo | Modelos (09/12/2026) |
|---|---|---|
| Extrator (2 Interpretar) | JSON estrito no schema único (seção 8.2); esforço de pensamento fixo e baixo; português | Claude Haiku 5.5 (medido na suíte: em uso) · Gemini 3.5 Flash-Lite (`minimal` ou `low`, candidato e reserva) |
| Narrador (5 Esclarecer) | Texto curto em português a partir do payload; seguir o tom; até 2 bolhas | Claude Haiku 5.5 com esforço `low` (medido em 01/12/2026: em uso) · Gemini 3.5 Flash-Lite com o tom pedido no prompt (candidato e reserva) |
| Transcrição de áudio (Entrada) | Áudio → texto em português | gpt-4o-transcribe (em uso; nenhum dos dois da dupla aceita áudio) |
| Leitura de imagem (Entrada) | Imagem → texto em JSON estrito | Claude Haiku 5.5 · Gemini 3.5 Flash-Lite (os dois leem imagem) |
| Embedding da busca (seção 10.1) | Vetor de significado em português, com tipo pergunta/documento | `gemini-embedding-001` com 1.536 dimensões (medido em 01/12/2026: em uso) · candidatos do framework de IA para a próxima medição: `text-embedding-3-small` e `-3-large` (OpenAI), `voyage-4` |
| Reranker da busca (seção 10.1) | Nota de relevância para cada candidato | `rerank-3-lite` (medido em 01/12/2026: em uso) · candidatos para a próxima medição: Cohere Rerank 4 e 5, Voyage `rerank-2.5`, Vertex AI Ranking |
| Reserva de cada papel (O5) | O mesmo contrato do papel | Nos papéis de texto e imagem, o outro modelo da dupla, que é de outro provedor, **testado no mesmo conjunto** antes de entrar (reserva não testada não é reserva). Na busca, a reserva é a própria busca sem a peça que falhou (seção 10.1) |

Regras da dupla, iguais às do framework de IA:
- **Esforço sempre explícito por chamada.** O padrão do Haiku pensa em todo turno (`medium`); o do Gemini é `minimal`. Antes de trocar de modelo, subir o esforço no mesmo modelo e medir.
- **Preço por token não é custo por turno:** o pensamento entra como saída. Haiku 5.5: US$ 0,10 / 0,50 por milhão (entrada / saída), cache a partir de 512 tokens. Gemini 3.5 Flash-Lite: US$ 0,30 / 2,50, cache a partir de 2.048 tokens. Conferidos em 09/12/2026; o detalhe está na página de modelos do framework de IA.
- **Versão fixa:** o modelo é identificado pelo id com versão, nunca por apelido; trocar o modelo é mudar o chatbot e passa pela medição.
- **Verificador ou juiz por modelo, quando houver, é da outra família que não a do narrador**, e é medida em amostra, nunca portão (seção 3.2).
- **Rota e retenção:** pela OpenRouter, com o roteamento de retenção zero ligado; toda rota entra na lista de operadores de dados do cliente.
- **Fine-tuning:** o chatbot não usa (seção 11.2); se um dia precisar, só no Gemini, pela Vertex AI.

**Material dos modelos — consulta obrigatória (09/12/2026).** Antes de escrever ou mudar prompt, chamada, schema, parâmetro, cache ou configuração da busca de um dos dois modelos, a pessoa ou o agente de código consulta o material daquele modelo na [página de Skills](https://app.notion.com/p/3ec175aaff5280bcb3bcfe6a1bc2a82a): a skill do modelo, a página do extrator e a do redator (aqui, narrador) naquele modelo, o guia de engenharia e operação da API do provedor e o guia de RAG; em dúvida entre os dois, o comparativo de provedores. O que o material diz vence a memória de quem escreve, inclusive a do agente de código, porque os provedores mudam parâmetros entre versões (a temperatura do Claude 5.x é o exemplo). Material desatualizado se corrige no mesmo dia, com a fonte.

**Quem escolhe e como (passo 0.6 da Etapa 0):** a escolha é do **arquiteto do chatbot**, não de uma regra automática. Ele decide o modelo de cada papel olhando três coisas:
1. **A arquitetura:** o tipo de fluxo (leve, médio ou conversacional) e o que cada papel precisa fazer nele.
2. **O desafio do cliente:** o que o teste de mesa exige (dados difíceis, respostas curtas que dependem da pergunta, tom da persona, mídia).
3. **O budget do cliente:** quanto ele pode pagar por conversa ou por mês, levantado na descoberta (seção 12.3).

A página de modelos do framework de IA (preço, características, combinações de partida) e a tabela acima são o apoio da decisão. Depois de escolhido, o modelo **passa pela medição da seção 4.4** (teste de conversa para extrator e narrador; medição da busca para embedding e reranker), com o critério escrito antes de rodar. Não passou → o arquiteto escolhe de novo. O modelo de cada papel, com a versão, o reserva e o resultado da prova, fica registrado na configuração do cliente e no `parametros.md`.

**O que fica fixo no serviço:** os parâmetros de cada modelo (esforço de pensamento fixo por chamada, formato do JSON; nunca temperatura nem prefill, seção 3.2), o schema estrito e o reparo. Modelo novo no catálogo entra primeiro no serviço, com parâmetros e medição na suíte geral; só depois fica disponível para os clientes.

**Como o modelo chega ao serviço:** junto com a configuração do cliente. Sem modelo configurado, vale o ponto de partida do serviço. O formato exato está no plano, para construir com aprovação.

### 4.3 Decisões do cliente: o quadro da Etapa 0 (decisão de 30/11/2026)

A máquina e o fluxo são um só. O que muda de um cliente para outro são **decisões tiradas das informações que o cliente traz**, tomadas no quadro da Etapa 0 (passo 0.6) e registradas na configuração. É para isso que o quadro serve: com os dados do cliente, monta-se a arquitetura e o fluxo dele, escolhendo, em cada ponto, a opção que o framework oferece.

| Decisão | Vem de qual informação do cliente | O que muda no atendimento |
|---|---|---|
| **Conexão do WhatsApp** | API oficial da Meta ou API de espelhamento | **Oficial:** janela de 24 h. Fora do horário, se a equipe só volta depois da janela (ex.: sexta 19h → segunda 8h), o chatbot avisa quando há atendimento humano e pede que o cliente chame de novo nesse horário; a nota registra a janela. **Espelhamento:** sem janela; o chatbot avisa a retomada e a equipe responde quando voltar |
| **Fora do horário** | Horário de cada setor e se há humano no fim de semana | A mensagem de retomada (`### FORA DO HORARIO`, com `{retomada}` calculada pela máquina) e, na conexão oficial, o pedido para chamar de novo |
| **Expiração do estado** (O11) | Conexão e como o cliente trabalha o ticket | Oficial: padrão de 24 h. Espelhamento: o prazo que o cliente definir, ou sem expiração enquanto o ticket estiver aberto |
| **Mídia** | O público manda áudio, foto, documento? | M1 só texto (mídia recebe resposta padrão) · M2 áudio transcrito · M3 imagem lida |
| **Buffer** | O público manda várias mensagens seguidas? | Janela do B3 (padrão 20 s) |
| **Modelo de cada papel** (seção 4.2) | Complexidade do atendimento e budget | Atendimento técnico ou com dados difíceis → primeiro subir o esforço de pensamento, depois comparar com o outro modelo da dupla; só coleta de dados simples → esforço mínimo. Escolha do arquiteto |
| **Setor regulado** (O2) | Segmento da empresa | Regulado: pediu pessoa, transfere na hora, sem perguntar o assunto |
| **Guarda dos dados** (O10) | Exigência do cliente | Prazo de retenção do registro e do estado |

O que **não** muda por cliente: as peças do fluxo, as regras da máquina (posições e tabela de transições, seção 8.1) e os obrigatórios O1 a O18. O O1 vale sempre: todo chatbot diz que é assistente virtual. Se o cliente precisar de algo que nenhuma opção cobre, ou vira opção nova do framework (vale para todos) ou o cliente vai para IA.


### 4.4 Medir antes de escolher (etapa obrigatória, decisão de 01/12/2026)

**Por que existe.** Um chatbot usa várias peças de inteligência artificial: uma lê o que o cliente escreveu (extrator), outra escreve a resposta (narrador), outras procuram a informação certa nos dados da empresa (embedding e reranker). Para cada peça há dezenas de opções, com preço, velocidade e qualidade diferentes. Propaganda, ranking da internet e "esse é o melhor" não servem para decidir: quase todos os testes públicos são em inglês e com tarefas que não são as nossas. A única forma segura de escolher é **testar no nosso caso, com perguntas como as que o cliente real faz, antes de colocar no ar.** Nenhum modelo, prompt ou peça da busca entra em produção sem passar por aqui.

**Como o teste é feito.**
1. **Base de teste:** as informações de uma empresa fictícia no mesmo formato que o cliente vai usar, com informações parecidas entre si de propósito ("horário da loja" × "horário do atendimento online"), porque é aí que a máquina erra.
2. **Perguntas-ouro:** centenas de perguntas do jeito que o cliente escreve no WhatsApp (abreviação, erro de digitação, sem acento), cada uma com a resposta certa marcada. Entram perguntas **sem** resposta nos dados e perguntas fora do negócio, para ver se a máquina sabe dizer "não sei".
3. **Rodada:** cada opção responde a todas as perguntas, nas mesmas condições; um programa confere o resultado, sem opinião humana no meio.
4. **Critério escrito antes** de ver o resultado, para ninguém escolher pelo gosto.

**O que é medido:** acerto; **erro perigoso** (responder com a informação errada ou inventar resposta quando a empresa não tinha aquela informação: tolerância máxima de 1%); transferência (não é erro, é a forma segura de não errar, mas demais e o chatbot não ajuda); custo por mil conversas; tempo de resposta; tom (educado, sem gíria, sem copiar frase pronta).

**Como se decide.** O teste não escolhe sozinho: mostra as opções lado a lado, e quem decide é o arquiteto (seção 4.2), olhando qualidade, custo e o budget do cliente. O teste aprova ou reprova a escolha.

**Quando repetir.** Sempre que algo mudar: troca de modelo, mudança nas instruções, cliente novo, mudança grande nas informações da empresa. Toda rodada fica guardada, com data, critério e resultado, para comparar antes e depois.

**Os dois testes, por papel.**

| Teste | Pergunta que responde | Serve para escolher | Ferramenta | Medidas |
|---|---|---|---|---|
| **Teste de conversa** | O chatbot inteiro, turno a turno, decide e fala certo? | Extrator, narrador, toda mudança de instrução | `scripts/rodar_casos.py` sobre os casos da suíte (`tests/casos/`), com os modelos reais | Movimento certo (meta 100%); JSON válido de primeira (meta 100%); resolvido pelo código; resposta de reserva (meta 0); falas recusadas pelo validador (meta 0); tom pela régua (`app/tom.py`); cópia de frase dos exemplos; custo e tempo por chamada (média, p95, por mil turnos) |
| **Medição da busca** | Quando o cliente pergunta, o sistema acha a informação certa? | Embedding e reranker (do serviço, iguais para todos) | `scripts/medir_rag.py` sobre bases fictícias e perguntas-ouro, em Postgres com pgvector | Etapa 1 (só a busca): certa entre as 20 e entre as 8, posição; etapa 2 (com a escolha do Investigar): acerto, erro perigoso (meta ≤ 1%), transferência; tempo de cada etapa e custo por mil turnos |

Cada caso de conversa nasce de uma regra do framework (todo obrigatório tem um caso que o prova), de um erro encontrado ("todo erro vira caso") ou de uma decisão nova. Os mesmos casos rodam de duas formas: sem IA (`pytest`, a leitura gravada no lugar do modelo, a cada mudança de código: prova a lógica) e com os modelos reais (`rodar_casos.py`, a cada troca de modelo ou de instrução: prova o modelo). Registro de cada rodada em `logs/rodada-*.jsonl` e `logs/rag-*.jsonl`, sempre com dado pessoal mascarado.

**Tamanho das informações.** Em português o modelo conta cerca de 2,2 caracteres por token (medido em 01/12/2026). O "Sobre a empresa" fica em 6 a 8 mil tokens (ideal), até 10 mil (bom), 10 a 15 mil (funciona, o sistema avisa) e acima de 15 mil não é aceito: divide, resume ou é caso de IA (seção 10).

**Limites.** O cliente dos casos é roteirizado; as perguntas-ouro são escritas por IA e podem soar mais arrumadas que um cliente real (por isso a Etapa 0 traz perguntas reais do cliente); com cerca de mil perguntas, diferença de 1 ponto está perto do acaso e empate técnico se decide por custo, tempo e erro perigoso.

**Custo do projeto.** Do início ao go-live, registra-se quanto custou construir: todas as rodadas de IA (fonte oficial: extrato da OpenRouter, por dia e por modelo), servidor, banco, monitoramento e domínio. O documento final mostra o custo de construir e o de manter (por mil conversas), e a próxima implantação começa com uma estimativa realista.

**Exemplo real (01/12/2026).** Para escolher o narrador, os mesmos 87 turnos rodaram quatro vezes (um modelo de outro provedor, hoje fora do framework, e o Claude Haiku 5.5 em três níveis de raciocínio); todas seguras (movimento 87/87), a escolha saiu do tom, do vazamento de bastidor e do custo. Depois as instruções foram reescritas e medidas de novo: custo por mil turnos de US$ 0,181 para US$ 0,130 e cópia de frase de 29 para 3 falas. Na busca, três embeddings e três rerankers em três empresas fictícias (969 perguntas): a escolha (Gemini 1.536 dimensões + rerank-3-lite) deu 97,1% de acerto, 0,4% de erro perigoso, cerca de 1,2 s a mais por resposta e cerca de 9% a mais no custo. Um embedding com o dobro de dimensões não acertou mais: sem o teste, pagaria mais por nada.

#### 4.4.1 Anexo: como os testes são feitos, passo a passo (procedimento de 01/12/2026)

Este anexo é o "como fazer" de quem vai rodar a medição num cliente novo ou trocar uma peça. São dois testes (A e B), para duas perguntas diferentes, e duas medidas a mais do modelo por assuntos (D).

**A. Teste de conversa (`scripts/rodar_casos.py`): o chatbot inteiro, turno a turno, decide e fala certo?** Serve para escolher o modelo do extrator e do narrador e para provar toda mudança de instrução.

1. **O caso.** Uma conversa roteirizada num arquivo `tests/casos/NN_nome.json`, com: a empresa fictícia atendida (a configuração no mesmo formato do campo de prompt); o dia e a hora da conversa (para testar horário sem depender do relógio); turno a turno, o que o cliente escreve; e o que tem de acontecer em cada turno (o movimento da máquina, o dado pedido, a posição depois do turno e o que fica gravado). Exemplo, o caso "resposta curta não é dado":

   | Turno | Cliente escreve | O que tem de acontecer |
   |---|---|---|
   | 1 | "Oi, queria um orçamento de máquina" | Boas-vindas, assunto "Orçamento", pede o CNPJ |
   | 2 | "sim" | "Sim" não é CNPJ: não grava nada, fica no mesmo ponto e pede o CNPJ de novo, dizendo por quê |
   | 3 | "12.345.678/0001-95" | Grava o CNPJ e passa ao próximo dado |

2. **De onde vem cada caso:** de um obrigatório (cada O1 a O18 tem um caso que o prova), de um erro encontrado ("todo erro vira caso": reproduz, corrige até passar, fica para sempre) ou de uma decisão nova.
3. **Duas formas de rodar os mesmos casos.** Sem IA (`pytest`): o caso traz a leitura gravada no lugar do modelo e prova a lógica da máquina, de graça, a cada mudança de código. Com os modelos reais (`rodar_casos.py`): a fala vai de verdade ao extrator e ao narrador, pela mesma rota da produção, e o histórico acumula as respostas reais; prova o modelo, a cada troca de modelo ou de instrução. Diferença de leitura entre o real e o gravado é olhada antes de aceitar a rodada: a leitura gravada à mão não pode virar validação circular.
4. **O que o script mede e imprime, por turno e no total:** movimento certo (meta 100%); JSON válido de primeira (meta 100%); turnos resolvidos pelo código, sem modelo; resposta de reserva (meta 0); falas recusadas pelo verificador (meta 0); tom pela régua automática (gíria, emoji, "alguém vai te responder", pedido sem "por favor", secura, termo interno); cópia de frase dos exemplos; custo e tempo por chamada de cada modelo (média, p95 e por mil turnos). Cada rodada grava `logs/rodada-AAAAMMDD-HHMMSS.jsonl`, sempre com dado pessoal mascarado.
5. **Estabilidade (seção 3.3):** cinco passagens completas da regressão; mesmo desfecho em pelo menos 99% das mensagens; divergência só aceita perto do limiar e explicada.
6. **Comparar modelos sem mudar a configuração:** `--narrador=<modelo>` e `--raciocinio=<esforço>`. Exemplo real: os mesmos 87 turnos, quatro vezes, deram a escolha do narrador (Claude Haiku 5.5 com esforço `low`) pelo tom, pelo vazamento de bastidor e pelo custo; depois da reescrita das instruções, o custo caiu para cerca de US$ 0,13 por mil turnos e a cópia de "poderia me informar" de 29 para 3 falas.
7. **Limites:** o cliente é roteirizado (não reage à resposta da IA); 87 turnos pegam erro de regra, mas são poucos para diferença fina entre modelos; a régua de tom pega o óbvio, não a elegância (por isso a leitura humana cega, seção 11.2).

**B. Medição da busca (`scripts/medir_rag.py`): quando o cliente pergunta, o sistema acha a informação certa?** Serve para escolher embedding, reranker e para provar mudança no formato das informações ou no limiar da escolha.

1. **As bases de teste.** Empresas fictícias de segmentos diferentes, no mesmo formato do `### SOBRE A EMPRESA` (seção 10), dentro da faixa de tamanho recomendada, com informações quase iguais de propósito (Aero Run × Aero Run Pro; óleo 5W30 × 0W20; horário da loja × horário do atendimento online; devolução × avaria na entrega), porque é aí que a máquina erra. Medição de 01/12: loja de calçados (111 entradas, 332 perguntas), oficina (91 entradas, 327 perguntas) e distribuidora (89 entradas, 310 perguntas).
2. **As perguntas-ouro.** Uma por linha, com a pergunta, a entrada certa e o tipo:

   ```json
   {"pergunta": "o TN-100 tem no 42?", "esperado": "tenis_aero_run", "tipo": "numero"}
   {"pergunta": "vcs tem estacionamento?", "esperado": "nenhuma", "tipo": "nenhuma"}
   {"pergunta": "quem ganhou o jogo ontem", "esperado": "fora_do_negocio", "tipo": "fora"}
   ```

   Proporção de partida: paráfrase como no WhatsApp (abreviação, erro de digitação, sem acento, com "oi, boa tarde" antes) cerca de 45%; literal 10%; número ou código 30%; sem resposta na base 10% (o certo é "não tenho" e transferir); fora do negócio 5% (o certo é a recusa curta). Antes de medir, `scripts/rag_proto.py validar` confere cada base: toda resposta certa existe, nenhuma pergunta repetida, toda entrada tem ao menos uma pergunta, tamanho dentro do limite.
3. **O que acontece com cada pergunta,** no mesmo Postgres com pgvector da produção, com busca exata: o embedding da pergunta; as três buscas (significado, 20; palavra sem acento e sem plural, 20; número ou código exato); a junção (RRF); o reranker dá nota às 20 e ficam as 8 melhores; na etapa 2, em 01/12 o extrator real escolhia uma das 8, "nenhuma" ou "fora do negócio", e o que não estivesse entre as 8 virava "nenhuma"; desde 28/12 quem escolhe é o Investigar, em código (seção 8.4), e a etapa 2 mede a escolha dele com o limiar de `config/faixas.yaml`.
4. **O que se mede.** Etapa 1 (só a busca): a certa está entre as 20? entre as 8? em que posição? quanto acharia só com a busca por significado? Etapa 2 (com a escolha, o que o cliente veria): acerto; **erro perigoso** (entrada errada, ou responder quando era "não tenho"; meta de no máximo 1%); transferência por segurança; tempo de cada etapa e custo por mil turnos. Os vetores ficam em cache (não se paga duas vezes o mesmo texto) e cada rodada grava `logs/rag-*.jsonl`, de onde a tabela se remonta (`--resumir=<log>`).
5. **Tempo, medido à parte:** uma pergunta por vez, como no atendimento real, sem o cache do embedding (`--latencia --paralelo=1`), com o tempo de cada etapa. Medido do lugar onde o serviço roda, porque a distância até o provedor pesa.
6. **Resultado e decisão de 01/12** (969 perguntas por combinação):

   | Combinação | Acerto (com resposta) | Com número ou código | "Não tenho" certo | Fora certo | Erro perigoso | Tempo a mais (média / p95) | Custo a mais por mil turnos |
   |---|---|---|---|---|---|---|---|
   | gemini-embedding-001 1.536 + rerank-3-lite (**escolhida**) | 97,1% | 95,5% | 95,6% | 100% | 0,4% | 1,15 s / 1,64 s | cerca de US$ 0,03 |
   | gemini-embedding-001 1.536 + rerank-5-pro | 96,8% | 94,8% | 96,7% | 100% | 0,2% | 1,29 s / 1,89 s | cerca de US$ 0,07 |
   | gemini-embedding-001 1.536, sem reranker | 95,9% | 93,8% | 95,6% | 100% | 0,5% | 0,78 s / 1,29 s | US$ 0 |
   | text-embedding-3-small + rerank-3-lite | 95,9% | 93,8% | 97,8% | 100% | 0,5% | 0,94 s / 1,13 s | cerca de US$ 0,03 |

   A busca no banco leva cerca de 0,02 s: o tempo é das chamadas pela internet. Dobrar as dimensões do embedding (1.536 → 3.072) não acertou mais.
7. **Limites:** as perguntas foram escritas por IA, seguindo regras, e podem soar mais arrumadas que um cliente real (por isso a Etapa 0 traz perguntas reais do cliente); cada pergunta é solta, sem a conversa anterior; as bases ficaram de 8,5 a 10,7 mil tokens (contagem real do modelo, cerca de 2,2 caracteres por token em português; a regra antiga de 3 ou 4 caracteres subestima de 30% a 45%), e uma base perto de 15 mil precisa de medição própria; com cerca de mil perguntas, diferença de 1 ponto está perto do acaso, e o empate se decide por custo, tempo e erro perigoso; alguns "erros perigosos" são discutíveis e a contagem é conservadora.

**D. Medição da tradução e replay (decisão de 28/12/2026).** Duas medidas a mais para o modelo por assuntos. O framework entrega a estrutura e o formato de partida; cada cliente tem o seu gold set, o seu tamanho e os seus campos. Antes de o chatbot estar no desenho novo, com registro do turno e Langfuse, os scripts rodam só em modo de prova.

1. **Medição da tradução** (`scripts/medir_traducao.py`): roda o extrator N vezes (padrão 5) sobre cada item do gold set e compara trecho a trecho com o que a pessoa marcou. Mede acerto exato (todos os trechos e atos iguais), acerto por trecho, cobertura da mensagem e estabilidade entre as passagens. Quem chama o modelo é uma função do projeto; o resultado vai para `clientes/<slug>/medicoes/<data>/` e para o experimento do Langfuse (seção 8.7). Serve para escolher o modelo do extrator e para provar mudança no prompt dele.
2. **Medição da ligação:** sobre o mesmo gold set, quantas ligações saem com âncora, quantas como marca não conferida e quantas no assunto errado. Marca não conferida demais → faltam termos (4.1.1); assunto errado → termo genérico ou repetido. Meta de partida: assunto errado com âncora em no máximo 1% das mensagens.
3. **Replay das conversas registradas** (`scripts/replay.py`): passa conversas já registradas (a tradução e os apontamentos guardados no registro do turno) de novo pelo núcleo, fora do ar e sem modelo, e lista onde o movimento, a guarda ou a ligação mudou. **Vem antes de qualquer mudança em produção:** cada divergência é explicada e vira caso na suíte antes de a mudança subir. Regras da rodada (decisão de 30/12/2026):
   - **Em lote, com registro.** Roda todas as conversas da pasta e grava em `docs/evals/rodadas/` o commit, a base (com a soma), os turnos lidos, rodados e pulados e as divergências. Rodada sem registro não conta.
   - **Turno pulado reprova,** com o motivo. Sem a tradução da época, o turno não roda, e o resto daquela conversa também sai como pulado, porque o estado já não é o mesmo. Rodada que não comparou nada também reprova.
   - **As conversas são do projeto,** em `clientes/<slug>/replay/`, no repositório privado dele, com o dado pessoal trocado por um fictício válido (CPF com dígito certo: `***` o parser recusaria). O framework traz só o mecanismo, o formato (`docs/evals/FORMATO.md`) e um exemplo inventado. A mensagem do cliente não vai para o registro da rodada.
   - **O núcleo é do projeto:** uma função `(estado, turno) → (estado, decisão)`. Projeto sem conversa registrada começa pela suíte de casos e passa a ter replay quando o registro do turno estiver no ar.
4. **Formato de partida do gold set**, um item por turno:

   ```json
   {"mensagem": "preciso da 2a via do boleto e quero cancelar", "ultima_fala": "Olá! Sou a Bia, assistente virtual…",
    "traducao": [{"trecho": "preciso da 2a via do boleto", "ato": "pedido"}, {"trecho": "quero cancelar", "ato": "pedido"}],
    "apontamentos": [],
    "ligacoes": [{"trecho": 0, "alvo": "Segunda via do boleto", "ancora": "A1:2a via"}, {"trecho": 1, "alvo": "Cancelamento", "ancora": "A1:cancelar"}]}
   ```

   Desenvolvimento, regressão e holdout separados por conversa; o que foi exemplo de prompt não mede.

**C. Comandos.** Quem roda com os modelos reais é o responsável, com as chaves carregadas do cofre de segredos; o agente nunca roda comando com segredo.

```
python -m pytest -q                                                   # sem IA, a cada mudança de código
python scripts/rodar_casos.py                                         # com os modelos reais
python scripts/rodar_casos.py --narrador=<modelo> --raciocinio=low    # comparar um papel
python scripts/replay.py clientes/<slug>/replay --nucleo app.maquina:replay   # conversas registradas, sem modelo
python scripts/medir_rag.py --limite=30                               # amostra da busca
python scripts/medir_rag.py                                           # etapa 1 completa
python scripts/medir_rag.py --embeddings=<a>,<b> --rerankers= --extrator=<a>:sem,<a>:<reranker>   # etapa 2
python scripts/medir_rag.py --latencia --paralelo=1 --limite=20       # tempo real
python scripts/medir_rag.py --resumir=<log>[,<log>]                    # remontar a tabela
```

Antes de toda rodada paga, o custo estimado é dito ao responsável; acima do limite combinado, só com o ok dele. Rodada já paga não se refaz: o cache e o `--resumir` reaproveitam. Toda rodada fica guardada em `clientes/<slug>/medicoes/<data>/` (por cliente) ou na pasta de rodadas do serviço, e a escolha vira ADR em `docs/architecture/decisions/`.

