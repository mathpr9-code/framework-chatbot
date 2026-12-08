# AGENTS.md — <nome do projeto>

Regras deste repositório para qualquer agente de código (Claude Code, Codex, Cursor e outros). Leia este arquivo
inteiro antes de qualquer passo. Ele é curto de propósito (junto com o CLAUDE.md, até 200 linhas): o detalhe fica nos
arquivos do mapa no fim, que você abre quando o assunto aparece.

Chatbot de pré-atendimento do cliente <cliente>, feito com o Framework Chatbot (porte P).

## Como trabalhar

- Fale sempre em português com o responsável.
- O plano em execução é `docs/plano-ativo.json`. Execute só o passo ativo, nos arquivos que ele permite. Fora disso a
  trava bloqueia: não tente contornar; explique na conversa o que precisa e por quê.
- O plano, este arquivo, o CLAUDE.md, os planos aprovados e as travas só o responsável muda. Mudança de escopo, passo
  novo ou plano novo: proponha na conversa e espere a aprovação.
- Toda decisão do responsável é registrada em `docs/decisoes/` antes de qualquer execução que dependa dela.
- Terminou o passo: mostre a evidência pedida e pare. Quem muda o estado (implementado → validado → autorizado) é o
  responsável. Testes verdes não autorizam publicar.
- Dúvida real: pergunte. O que já foi decidido (aqui, em `docs/decisoes/` ou no plano) não se pergunta de novo.
- Erro de modelo se corrige na arquitetura (tirar atribuição do LLM, pôr verificação em código), nunca com remendo de
  prompt. Todo erro vira caso da suíte antes da correção.

## Regras de arquitetura (framework, seções 3.1, 3.2 e 3.3)

- O LLM traduz e redige; o código verifica, decide e executa. Transferir, gravar campo, encerrar, escolher resposta
  e setor são decisões da máquina, por tabela.
- Toda LLM tem verificador em código na entrada e na saída. A máquina só recebe a leitura verificada.
- O extrator só traduz: atos do catálogo com trecho literal; nunca julgamento nem decisão; sem o histórico.
- Decisão de julgamento por sinais em três faixas (clara a favor, clara contra, ambígua → caminho seguro definido).
- O payload do narrador é orientação da máquina, nunca frase pronta; variáveis chegam resolvidas.
- Medir antes de escolher: modelo, prompt, embedding, reranker ou limiar só entram com critério escrito antes.

## Stack (framework, seção 15.8)

- Python, `pytest` como suíte, Bandit na segurança do código e `requirements.txt` com versão fixa (`==`).
  Dependência nova entra no `requirements.txt` no mesmo commit em que entra no código.

## Comandos

```
python -m pip install -r requirements.txt          # dependências
python -m bandit -q -ll -r . -x ./tests,./.venv    # segurança do código
python -m pytest -q                                # verificação (precisa estar verde)
python .claude/hooks/trava.py conferir .           # plano, instruções e referências
git config core.hooksPath .githooks                # uma vez por clone: liga a trava do Git
```

## Segredos

- Nenhum `.env` no Git; só o `.env.example`, com os nomes. Chaves privadas só no cofre.
- O agente não lê `.env*`, não imprime variáveis de ambiente e não roda comando com segredo; quem roda é o responsável.

## Onde está cada coisa (abra quando o assunto aparecer)

| Assunto | Arquivo |
|---|---|
| Passo ativo, arquivos permitidos, critério e estado | `docs/plano-ativo.json` |
| Texto completo de cada plano aprovado | `docs/planos/` |
| Decisões do responsável, uma por arquivo, com data e motivo | `docs/decisoes/` |
| Passos concluídos, com data e prova (commit, teste) | `docs/historico.md` |
| O que está em aberto | `docs/pendencias.md` |
| Regras que valem só para uma parte do código | `.claude/rules/` |
| As travas e o que cada uma bloqueia | `.claude/hooks/trava.py` |
