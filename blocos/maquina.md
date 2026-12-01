# Bloco: Máquina

Papel: decidir o turno e redigir a resposta. É o chatbot propriamente dito.
Entra: pedido do `POST /atender` (bloco Carregar), com o token de serviço no cabeçalho.
Sai: `duplicada`, `texto` (até 2 bolhas separadas por `|||`) e `acoes` (`campos_personalizados`, `nota_interna`, `transferir_para`); ou erro 401, 409, 422 ou 5xx com `id` rastreável.
Nós ou módulos (serviço da máquina, `docs/maquina.md`; fluxo v1.5): 1 Entrada do serviço (token, configuração, trava, mensagem repetida, estado, índice das informações) → 2 Caminho por regra (sem LLM) → **2b Buscar nas informações (RAG)** → 3 Interpretar (extrator, escolhe entre os candidatos) → 4 Validar → 5 Investigar e Resolver (máquina de estados, 15 regras em ordem fixa) → 6 Esclarecer (narrador) → 7 Ações → 8 Gravar (estado e registro do turno).
Usa LLM: sim, dois papéis: extrator (`app/prompts/extrator.md`, schema estrito gerado da configuração) e narrador (`app/prompts/narrador.md`). O modelo de cada papel vem do catálogo e é escolhido por cliente (framework, seção 4.2); ponto de partida medido: extrator `anthropic/claude-haiku-5.5` (raciocínio desligado), narrador `anthropic/claude-haiku-5.5` (raciocínio `low`). Parâmetros por família em `llm._parametros_do_modelo`. A busca usa dois modelos que não redigem texto: embedding e reranker (abaixo).
Parâmetros por cliente: nenhum no código; a configuração vem no pedido (campo de prompt).
Depende de: Postgres (schema próprio, papel com permissão mínima) com pgvector; OpenRouter (LLM, embedding e rerank); Langfuse.

## 2b Buscar nas informações (RAG híbrido) — decisão de 01/12/2026

**Quando roda:** só quando o caminho por regra não resolveu o turno (o turno vai ao extrator). Turno resolvido por regra (CPF, número da opção, "sim" contra pergunta sim/não) não busca nada.

**Indexação (no passo 1):**
- O SOBRE (`### SOBRE A EMPRESA`) vira entradas como hoje (`app/respostas.py`), mais o **catálogo**: bloco `##` em lista com campos separados por `|` = uma entrada por linha (formato em `docs/contratos/campo-prompt.md`).
- A cada turno, a máquina calcula o hash do SOBRE. Mudou → grava as entradas da versão nova (texto, `tsvector` em português sem acento, tokens exatos) e gera o embedding só das entradas que ainda não têm vetor. A busca por palavra e por código já funciona na hora; a por significado entra quando os vetores ficam prontos.
- Tamanho do SOBRE: ideal de 6 a 8 mil tokens; até 10 mil, bom; de 10 a 15 mil, aviso no diagnóstico; acima de 15 mil, 422 explicando o que dividir ou resumir. Nunca corta em silêncio.

**Busca (a cada turno que vai ao extrator):**
1. A mensagem do cliente vai **mascarada** (sem CPF, telefone etc.) ao embedding, com `input_type` de pergunta. A máscara não pode apagar código de produto.
2. Três buscas, filtradas por empresa e chatbot, sem índice aproximado (busca exata):
   - por significado: 20 entradas mais próximas (cosseno);
   - por palavra: 20 entradas (`portuguese` + `unaccent`, palavras ligadas por OU);
   - exata: entradas com o mesmo número ou código.
3. Junta as três por RRF (k = 60) e fica com as 20 melhores.
4. Reranker nas 20 → as **8 melhores** viram os candidatos.

**Extrator:** recebe os 8 candidatos (id, título, texto) **na mensagem do usuário**, junto do estado e da conversa, para as instruções fixas continuarem em cache. Aponta um id, `nenhuma` ou `fora_do_negocio`. O roteamento (`## Quem atende o quê`) e os assuntos continuam sempre no prompt, sem depender da busca.

**Decisão em código:** id fora dos candidatos → vale `nenhuma` ("não tenho essa informação" e transfere, com a dúvida na nota). Sem limiar de nota do reranker: a medição mostrou que o extrator restrito aos candidatos já fica dentro da meta.

**Modelos (variáveis do `.env`, iguais para todos, como os outros modelos):**
- `MODELO_EMBEDDING = google/gemini-embedding-001`, cortado em **1.536** dimensões e normalizado (Matryoshka);
- `MODELO_RERANK = mongodb/rerank-3-lite`.

Trocar o embedding exige reindexar todas as bases e medir de novo; trocar o reranker exige medir de novo.

**Banco (migração nova):** tabelas de entradas (por empresa, chatbot e hash do SOBRE: id, texto, `tsvector`, tokens exatos) e de vetores (`vector(1536)`, modelo). RLS filtrando pela empresa da sessão; o papel `mp_chatbot_app` continua sem DELETE: as versões antigas do SOBRE saem pela limpeza automática de 90 dias (O10).

**Medição que aprovou a escolha (01/12/2026; `scripts/medir_rag.py`, bases em `tests/rag/`):** 969 perguntas-ouro em 3 empresas fictícias; com o extrator: 97,1% de acerto nas perguntas com resposta, 0,4% de erro perigoso, 100% das perguntas fora do negócio recusadas; cerca de +1,15 s por turno (média, medido do notebook) e +US$ 0,031 por mil turnos. Detalhe e tabela completa: framework, seção 10.1.

## Regras

Máquina de estados das seções 8, 8.1 e 8.2 (posições, tabela de transições fixa, schema por posição, regras sem LLM) e tabela de respostas do cliente (seção 10); controle do turno da seção 5.1 (pergunta aberta, caminho por regra, busca, eventos com trecho literal, transições permitidas, resposta só de candidato, narrador só com a entrada escolhida); o LLM lê e redige, o código decide; nomes para o LLM, IDs para o n8n; nunca finaliza o ticket; dado pessoal mascarado em registro, log, narrador e embedding.

## Erros previstos

- JSON inválido do extrator → 1 reparo, depois `clarify`. Recusa, corte ou erro do provedor → leitura falhada.
- Narrador falha ou mostra bastidor → uma nova tentativa, depois a resposta montada pela máquina.
- Configuração inválida → 422 com a seção; SOBRE acima de 15 mil tokens → 422.
- **Busca, sempre marcada no `diagnostico` (`busca`: `completa`, `sem_embedding`, `sem_rerank`, `lista_inteira`):**
  - embedding fora do ar ou acima de 2 s → busca só por palavra e código;
  - reranker fora do ar ou acima de 2 s → os 8 primeiros do RRF;
  - banco da busca fora do ar → a lista inteira de entradas (cabe pelo limite de tamanho);
  - em nenhum caso o cliente fica sem resposta, e a regra "id só entre os candidatos mostrados" vale sempre.

## Testes

- Casos TUR-001 a TUR-006 (seção 5.1); `pytest` (suíte inteira, inclusive via HTTP), com embedding e reranker falsos.
- Busca: testes do formato do catálogo e dos tokens exatos; busca no Postgres com pgvector (pulados sem `TESTE_DATABASE_URL`); cada reserva da busca provocada.
- `scripts/rodar_casos.py` com os modelos reais (movimento e JSON 100%, antes e depois).
- `scripts/medir_rag.py` com as bases de `tests/rag/` sempre que mudar embedding, reranker, formato do SOBRE ou prompt do extrator.
- Replay pelo registro (o registro guarda os candidatos mostrados ao extrator).

## Obrigatórios (framework, seção 3.1)

O1 aviso de assistente virtual · O2 pessoa a qualquer momento · O3 só informações do negócio · O4 regra da conexão (janela de 24 h só na API oficial) · O5 modelo reserva por papel · O6 orçamento de tempo (embedding e reranker entram nele) · O7 modelos fixados por versão · O8 resistente a manipulação · O9 limite de consumo · O10 retenção e exclusão (inclui as versões antigas do SOBRE) · O11 estado expira pela regra do cliente · O12 turno como par · O15 métricas por turno · O16 posição só por transição aceita e resposta só pela tabela de respostas, entre os candidatos da busca. Nenhum se desliga por configuração.

Status: pronto (etapas 1 a 4), em produção. Busca (2b): desenhada e medida em 01/12/2026; a construir.
