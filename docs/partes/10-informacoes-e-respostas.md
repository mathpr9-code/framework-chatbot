> Parte do [Framework Chatbot](https://github.com/mathpr9-code/framework-chatbot). Gerada do `FRAMEWORK.md`, o documento único: edite lá, não aqui.

## 10. Informações do negócio e tabela de respostas

Hoje no `### SOBRE A EMPRESA` do campo de prompt; na tela nova, campo "Informações do negócio", abaixo do Prompt. O implantador cola o texto **neste formato** — seções com `##` e perguntas com `P:` / `R:`:

```
## Sobre
Uma ou duas frases sobre o negócio.

## Contato e endereço
Telefone, WhatsApp, e-mail, endereço, site, redes.

## Horário
Dias e horários de funcionamento.

## Produtos e serviços
- Nome do item | código | preço (só se o cliente quiser que o chatbot informe) | tamanho, cor, quantidade, prazo

## Formas de pagamento e entrega
...

## Perguntas frequentes
P: Pergunta como o cliente faz?
R: Resposta curta e completa.
```

Regras para quem cola:
- Só o que o chatbot pode dizer a qualquer cliente. O que não estiver aqui, ele transfere.
- Uma informação por linha; nada de texto corrido de site.
- Preço, prazo e promoção só se o cliente garantir que estão atualizados.
- Seções vazias podem ser apagadas; seções novas podem ser criadas com `##`.
- **Catálogo:** uma linha por item, `- Nome | campo | campo`, com o nome primeiro; cada linha vira uma entrada. Código, preço e medida escritos como o cliente digita (`TN-100`, `R$ 299,90`, `5 litros`); nome e código únicos. Lista sem `|` continua sendo uma entrada só.
- Cada informação em um lugar só; informações parecidas com títulos claros e diferentes ("Horário da loja" × "Horário do atendimento online").

**Tamanho das informações** (decisão de 01/12/2026), em tokens (o modelo conta cerca de 2,2 caracteres por token em português, medido em 01/12/2026: mil tokens são uns dois terços de página):

| Tamanho | Situação |
|---|---|
| 6 a 8 mil | ideal |
| até 10 mil | bom: é o limite recomendado |
| 10 a 15 mil | funciona, com aviso no diagnóstico: resumir |
| acima de 15 mil | recusado na configuração (422): dividir ou resumir; se o negócio precisa de tanto, é IA (seção 2.1, linha 5) |

Quanto mais informação, mais entradas parecidas a busca e o extrator precisam separar, e mais caro e lento fica cada turno.

**Tabela de respostas.** Cada bloco `##` e cada par `P:`/`R:` vira uma entrada com ID, gerada pelo serviço a partir do `### SOBRE A EMPRESA`; na Etapa 0 (passo 0.5) ela é registrada em `clientes/<slug>/respostas.yaml`, só como registro (o serviço não lê esse arquivo):

```yaml
respostas:
  horario:
    texto: "Atendemos de segunda a sexta, das 8h às 18h."
    dono: recepção
    atualizado_em: 2026-11-30
  forma_pagamento:
    texto: "Pix, cartão em até 3x e boleto."
    dono: financeiro
    atualizado_em: 2026-11-30
```

Regras da tabela:
- **Por solicitação** (03/12/2026): cada pergunta ou pedido da mensagem é conferido sozinho contra a tabela.
- **Tem entrada:** responde só com ela; o narrador recebe só essa entrada, nunca a base inteira.
- **Não tem entrada, ou o extrator devolveu "nenhuma":** "não tenho essa informação" nomeando o assunto; se era a única solicitação, transfere com o assunto na nota interna; se havia outras, responde as que sabe e pergunta "posso transferir você?" (seção 9, regra 3) (O3).
- **Pergunta fora do negócio:** recusa curta, com cordialidade, sem transferir; a conversa segue de onde estava (O3).
- **Mesma entrada já respondida no turno anterior:** não repete o texto; transfere.
- **Número, valor ou prazo que não está na entrada:** vale a resposta montada pela máquina (seção 5.1).

Ninguém recebe a tabela inteira: a busca (seção 10.1) traz as 8 entradas mais próximas de cada pergunta, e **o Investigar escolhe**, em código, a que responde (seção 8.4; decisão de 28/12/2026, no lugar do extrator escolher). Só as entradas escolhidas vão para o narrador. A tabela de respostas é parte do **pacote do cliente**, junto com os assuntos e os termos (4.1.1), o catálogo de perguntas (8.5) e a persona.

**Como a tabela chega ao serviço (decisão de 30/11/2026):** gerada do próprio `### SOBRE A EMPRESA`, que o implantador escreve como sempre. Cada bloco `##` e cada par `P:`/`R:` vira uma entrada com id (`horario`, `p_voces_entregam`). Cada bloco pode ter a linha `Dono: … | Atualizado: dd/mm/aaaa`; sem ela, o chatbot funciona e o diagnóstico avisa (o gate da Etapa 0 exige). O bloco `## Quem atende o quê` não vira resposta: descreve os assuntos para o apontador (lista fechada) e para o implantador escolher os termos. O Investigar escolhe o id entre os candidatos ou diz `nenhuma` (lacuna de cobertura); pergunta fora do negócio é recusa curta.

### 10.1 Busca híbrida nas informações (RAG) — decisão de 01/12/2026

Vale para todo chatbot, do menor ao maior, igual para todos os clientes.

| Passo | Quem | O que faz |
|---|---|---|
| Indexar | código + embedding | Quando as informações mudam (o código compara a "impressão digital" do texto a cada turno), cada entrada é gravada com o texto, as palavras em português sem acento, os números e códigos que ela traz e o vetor de significado. Só as entradas novas pagam embedding |
| Buscar | código + embedding | Só nos turnos que vão ao extrator, uma vez por pergunta da mensagem (03/12/2026). Cada pergunta, com o dado pessoal mascarado, é buscada de três jeitos, na base daquela empresa: por significado (20 mais próximas), por palavra (20) e por número ou código (exata). As três listas são juntadas (RRF) |
| Reordenar | reranker | As 20 recebem uma nota de relevância; as **8 melhores** são os candidatos |
| Escolher | código (Investigar) | Para cada pergunta, escolhe um dos candidatos pela nota do reranker, pelo código ou número exato e pelo atributo pedido no trecho; duas entradas parecidas → ponta `a_esclarecer`; nenhuma clara → lacuna de cobertura (seção 8.4; 28/12/2026, no lugar do extrator) |
| Decidir | código | Só vale entrada que estava entre os candidatos; o resto é lacuna de cobertura (O3). Embedding e reranker só ordenam; o limiar da escolha fica em `config/faixas.yaml` e é calibrado com as perguntas-ouro (seção 3.3) |

**Reservas** (O5, O6, O13), sempre marcadas no diagnóstico: embedding fora do ar ou acima de 2 s → busca por palavra e código; reranker fora do ar ou acima de 2 s → os 8 primeiros da lista juntada; banco da busca fora do ar → a tabela inteira (cabe pelo limite de tamanho). O cliente nunca fica sem resposta.

**Sem índice aproximado:** com até cerca de mil entradas por cliente, a busca compara a pergunta com todas as entradas (busca exata). É mais precisa que um índice aproximado e rápida o bastante.

**Escolha por medição (01/12/2026).** Três empresas fictícias no formato desta seção (loja com catálogo, oficina, distribuidora), com 969 perguntas-ouro escritas como o cliente escreve no WhatsApp (paráfrases, abreviações, erros de digitação, 30% com número ou código, 10% sem resposta na base, 5% fora do negócio). Meta escrita antes: pelo menos 90% de acerto nas perguntas com resposta e no máximo 1% de erro perigoso (responder com a entrada errada, ou responder quando não havia resposta).

| Combinação | Acerto (com resposta) | Erro perigoso | Tempo a mais | Custo a mais por mil turnos |
|---|---|---|---|---|
| Gemini embedding 1.536 + rerank-3-lite (**escolhida**) | 97,1% | 0,4% | +1,15 s | +US$ 0,031 |
| Gemini embedding 1.536 + rerank-5-pro | 96,8% | 0,2% | +1,29 s | +US$ 0,066 |
| Gemini embedding 1.536, sem reranker | 95,9% | 0,5% | +0,78 s | US$ 0 |
| text-embedding-3-small + rerank-3-lite | 95,9% | 0,5% | +0,94 s | +US$ 0,031 |

O que a medição ensinou: a busca híbrida acha a entrada certa entre as 8 em quase 100% das perguntas com qualquer embedding; o ganho vem de pôr a certa em primeiro e de escolher só entre poucos candidatos (em 01/12 quem escolhia era o extrator; desde 28/12 é o Investigar, e a medição se refaz com o limiar da escolha); dobrar as dimensões do embedding (1.536 → 3.072) não mudou nada; perguntas com número e código precisam da busca exata, porque o embedding sozinho erra com números. Toda troca de embedding, reranker, formato das informações ou instruções do extrator refaz a medição (`scripts/medir_rag.py`, bases em `tests/rag/`).

