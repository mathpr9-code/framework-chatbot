# AGENTS.md — <nome do projeto>

Regras deste repositório para qualquer agente de código (Claude Code, Codex, Cursor e outros). Leia este arquivo
inteiro antes de qualquer passo. Ele é curto de propósito (junto com o CLAUDE.md, até 200 linhas): o detalhe fica nos
arquivos do mapa no fim, que você abre quando o assunto aparece.

Chatbot de pré-atendimento do cliente <cliente>, feito com o Framework Chatbot (porte P).

## Como trabalhar

- Fale sempre em português com o responsável.
- O plano em execução é `docs/plano-ativo.json`. Execute só o passo ativo, nos arquivos que ele permite. Fora disso a
  trava bloqueia: não tente contornar; explique na conversa o que precisa e por quê.
- O plano, este arquivo, o CLAUDE.md, os planos aprovados e as travas só o responsável muda. Plano que
  muda é substituído em arquivo novo, nunca editado; o começo da sessão diz qual vale (`docs/plans/README.md`).
- Tudo que não está escrito no passo ativo (recomendação, refatoração, dependência, arquivo novo, mudança de abordagem,
  passo ou plano novo) é proposta com contexto, no campo `proposta` do passo e na conversa: o quê, por quê, o que
  verificou, o que testou, o que muda. Só executa com o sim (regra 16). O sim é a palavra `autorizo`, escrita pelo
  responsável no campo `autorizacao` do passo: ok na conversa não libera nada, e sem ela nem registro (decisão,
  histórico, pendência, handoff) se escreve. O terminal passa pela mesma trava.
- Ferramenta que age fora do repositório (MCP que muda, banco, n8n, envio por HTTP) só se estiver em
  `ferramentas_permitidas` do passo. Bloqueou por engano: mostre o comando e pare; o caso entra em `tests/test_comandos.py`.
- Toda decisão do responsável é registrada em `docs/decisoes/` antes de qualquer execução que dependa dela.
- Ao fim da sessão: `docs/plans/handoff.md`, `docs/historico.md` e `docs/pendencias.md` atualizados.
- Terminou o passo: mostre a evidência pedida e pare. Quem muda o estado (implementado → validado → autorizado) é o
  responsável. Testes verdes não autorizam publicar.
- Dúvida real: pergunte. O que já foi decidido (aqui, em `docs/decisoes/` ou no plano) não se pergunta de novo.
- Erro de modelo se corrige na arquitetura (tirar atribuição do LLM, pôr verificação em código), nunca com remendo de
  prompt. Todo erro vira caso da suíte antes da correção, escrito na etapa onde o erro nasceu, achada pelo rastro do
  turno (registro e trace no Langfuse); o passo `correcao` leva a `causa` (regra 16).

## Regras do framework — uma por etapa

0. Etapa 0 antes de configuração: escolha Chatbot × IA, descoberta, teste de mesa e gate assinado (seção 12).
1. Obrigatórios O1 a O18 valem para todo cliente; mudar um bloco não pode quebrar nenhum (seção 3.1).
2. O LLM traduz; o código verifica, decide e executa. Toda LLM tem verificador na entrada e na saída (seção 3.2).
3. O extrator só traduz: sem ver o estado, devolve trechos literais da mensagem atual com ato e menções; nenhum campo
   de assunto, posição, resposta, setor ou transferência. Ligar é do código (A1 a A5, F4b); o apontador só escolhe na
   lista fechada, e isso é marca não conferida (seções 3.2, 8.3).
4. O estado é do código, por assunto: situação, pontas e expectativa só mudam por ligação conferida ou guarda T0 a T8
   satisfeita; marca não conferida nunca fecha, transfere nem coleta. Toda pergunta sai do catálogo e é gravada como
   expectativa antes do envio (seções 8 a 8.6).
5. Escopo, termos, dados e respostas vêm do pacote do cliente; o Investigar escolhe a entrada da busca em código; sem
   assunto ou sem dado, lacuna de cobertura: alerta, aviso honesto e equipe (seções 4.1.1, 8.4, 10, 10.1). Cada fato em
   um lugar, com dono, responsável, data e validade; a máquina só lê por `app/base.py`; vencido não é dito (seção 10.2).
   Responde com o que tem e diz o que falta; só pergunta a opção que muda a resposta, com o que a base tem; pergunta
   repetida é explicada de outro jeito e, na terceira vez, transfere (seção 8.4).
6. Decisão por sinais em três faixas, limiares em `config/faixas.yaml`; a confiança do modelo nunca decide (3.3).
7. O narrador recebe orientação, nunca frase; variáveis chegam resolvidas; verificador antes de enviar (seção 7.1).
   Fala reaproveitada só com chave exata, feita de tudo o que o narrador recebe (`app/cache.py`, seção 7.2).
8. Modelos de texto: Claude Haiku 5.5 e Gemini 3.5 Flash-Lite, um reserva testada do outro; esforço fixo por
   chamada; nada de temperatura nem prefill; material da página de Skills antes de prompt ou parâmetro (seção 4.2).
9. Medir antes de escolher: critério escrito antes, rodada guardada, escolha em ADR (seção 4.4).
10. Tom fixo, piso de hospitalidade e conversas de referência, provados por medição e leitura humana (seções 11.1
    a 11.3; skill `.claude/skills/hospitalidade-conversacional/`).
11. Todo erro vira caso da suíte antes da correção; nada sai com a suíte vermelha. Langfuse Cloud em todo turno
    (sessão, trace, observações, `agente_id`, oito scores, prompts por rótulo); replay das conversas registradas antes
    de mudança em produção, com registro da rodada; turno pulado reprova (O18, seção 8.7, anexo 4.4.1).
12. Saída de modelo que vai para nota, campo, página ou banco é codificada para o destino (seção 3.2).
13. Travas: só o passo ativo de `docs/plano-ativo.json`, no estado `planejado`; commit só com pytest e bandit
    verdes; publicação só no estado `autorizado`; go-live só com a auditoria aprovada do commit (seção 15.3).
14. Stack Python: `requirements.txt` fixo, `pytest`, `bandit`, `ruff`, `pip-audit`, depuração no VS Code (seções 15.7 e 15.8).
    Arquivo e pasta só onde a árvore prevê; o que é só do projeto, o responsável declara em `arvore_do_projeto`.
15. Instruções em três camadas, até 200 linhas no que carrega sempre (seção 15.1).
16. Perguntar com contexto, corrigir na causa, sem remendo: nada fora do passo ativo sem proposta (o quê, por quê,
    verificado, testado, impacto) e sem o `autorizo` no passo; toda correção segue o rastro do turno (registro e trace no Langfuse)
    até a etapa onde o erro nasceu, o caso é escrito nela, a correção é feita nela e a suíte inteira roda depois;
    nenhum if para um caso, except que engole erro, valor fixo para passar teste ou ajuste de prompt para tapar erro
    de código. A trava do commit confere (trava.py conferir-passo, ruff; seção 15.3).
17. Comando que mexe no que é do responsável (instalar o que é protegido, enviar ao GitHub, deploy, banco, n8n, segredos)
    o agente não roda por conta própria: entrega pronto, diz onde rodar (terminal do WSL, ou Git Bash quando for o caso)
    e o que deve aparecer; o responsável roda e devolve a saída. Testes, conferências e auditoria, o agente roda (15.3).

O como de cada regra, para a parte do código em que ela vale, está em `.claude/rules/`.

## Stack (framework, seção 15.8)

- Python, `pytest` como suíte, Bandit na segurança do código, `ruff` no código limpo (regras no `pyproject.toml`) e
  `requirements.txt` com versão fixa (`==`), a mais recente do PyPI ao fixar.
  Dependência nova entra no `requirements.txt` no mesmo commit em que entra no código.

## Comandos (Linux; no Windows, terminal do WSL)

```
python3 -m venv .venv && source .venv/bin/activate  # uma vez; depois, só ativar, antes de abrir o Claude Code
python -m pip install -r requirements.txt          # dependências
python -m bandit -q -ll -r . -x ./tests,./.venv    # segurança do código
python -m ruff check .                             # código limpo (regra 16)
python -m pytest -q                                # verificação (precisa estar verde)
python .claude/hooks/trava.py conferir-passo .     # proposta, causa e remendo (regra 16)
python .claude/hooks/trava.py conferir .           # plano, instruções e referências
python scripts/conferir_arvore.py                  # cada coisa no seu lugar (seção 15.8)
python -m app.base clientes/<slug>                 # alcance: toda pergunta chega a uma resposta em dia (10.2)
python scripts/replay.py clientes/<slug>/replay --nucleo app.maquina:replay   # conversas registradas (4.4.1 D)
python scripts/auditar.py                          # tudo isto, antes do go-live; grava o registro do commit (15.3)
python scripts/trazer_framework.py --conferir      # a cópia do framework é a original
git config core.hooksPath .githooks                # uma vez por clone: liga a trava do Git
```

## Commits — regra obrigatória

- Autor e committer: <nome do responsável> <<e-mail do responsável>>. Antes do primeiro commit da sessão, conferir com
  `git config user.name` e `git config user.email`.
- Co-autoria também no nome do responsável: a mensagem termina com a linha
  `Co-Authored-By: <nome do responsável> <<e-mail do responsável>>`. Nenhum outro nome, nenhuma linha de co-autoria do
  agente, sem link de sessão e sem assinatura de ferramenta, no commit e na descrição de PR. A trava do Git confere.
- Mensagem em português, dizendo o que mudou e por quê, com a linha `Passo: <id>` do passo ativo.

## Segredos

- Nenhum `.env` no Git; só o `.env.example`, com os nomes. Chaves privadas só no cofre.
- O agente não lê `.env*`, não imprime variáveis de ambiente e não roda comando com segredo; quem roda é o responsável.

## Onde está cada coisa (abra quando o assunto aparecer)

| Assunto | Arquivo |
|---|---|
| Passo ativo, arquivos permitidos, critério e estado | `docs/plano-ativo.json` |
| Texto inteiro de cada plano aprovado | `docs/plans/` |
| Onde o trabalho parou e o que vem depois | `docs/plans/handoff.md` |
| Decisões do responsável, uma por arquivo, com data e motivo | `docs/decisoes/` |
| Passos concluídos, com data e prova (commit, teste) | `docs/historico.md` |
| O que está em aberto, com responsável | `docs/pendencias.md` |
| ADR: escolha de peça com medição | `docs/architecture/decisions/` |
| Banco: migrações numeradas; modelo de dados | `db/migrations/`, `docs/data/` |
| Rodadas de medição; registros da auditoria | `docs/evals/rodadas/`, `docs/auditorias/` |
| Limiares das três faixas por campo | `config/faixas.yaml` |
| Material dos modelos (Haiku 5.5, Gemini 3.5 Flash-Lite) | página de Skills: https://app.notion.com/p/3ec175aaff5280bcb3bcfe6a1bc2a82a |
| Piso de hospitalidade: como toda fala ouve, responde, lê o momento e fecha | `.claude/skills/hospitalidade-conversacional/` |
| O framework, em partes, para consulta; não se edita (seção 15.8) | `docs/framework/`, trazido por `scripts/trazer_framework.py` |
| Regras que valem só para uma parte do código | `.claude/rules/` |
| As travas e o que cada uma bloqueia | `.claude/hooks/trava.py` |
