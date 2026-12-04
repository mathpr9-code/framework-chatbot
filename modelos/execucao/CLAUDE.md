# CLAUDE.md — <nome do projeto>

Chatbot de pré-atendimento do cliente <cliente>, feito com o Framework Chatbot (porte P). Este arquivo é curto de
propósito: até 200 linhas (padrão da Anthropic: arquivo longo reduz a obediência). Detalhe e histórico ficam em `docs/`.

## Plano ativo

O plano em execução é `docs/plano-ativo.json`: passo ativo, arquivos permitidos, critério, evidência e estado.

## Como trabalhar

- Fale sempre em português com o responsável.
- Execute só o passo ativo do plano, nos arquivos que ele permite. Fora disso a trava bloqueia: não tente contornar;
  explique na conversa o que precisa e por quê.
- O plano, este arquivo e as travas (`.claude/`, `.githooks/`, `.github/workflows/`) só o responsável muda.
  Mudança de escopo, passo novo ou plano novo: proponha na conversa e espere a aprovação.
- Terminou o passo: mostre a evidência pedida e pare. Quem muda o estado (implementado → validado → autorizado) é o
  responsável. Testes verdes não autorizam publicar.
- Erro de modelo se corrige na arquitetura (tirar atribuição do LLM, pôr verificação em código), nunca com remendo de
  prompt. Todo erro vira caso da suíte antes da correção.
- Dúvida real: pergunte. O que já foi decidido (aqui ou em `docs/`) não se pergunta de novo.
- Teste falhou ou a máquina decidiu errado: rode `python -m pytest <teste> -x -l --tb=long` e relate o teste, o
  arquivo e a linha onde pôr o ponto de parada e as variáveis a conferir; a depuração no VS Code (Python Debugger) é
  do responsável. Nenhum `breakpoint()` ou `pdb` fica no código.

## Regras de arquitetura (framework, seções 3.1, 3.2 e 3.3)

- O LLM traduz e redige; o código verifica, decide e executa. Transferir, gravar campo, encerrar, escolher resposta
  e setor são decisões da máquina, por tabela.
- Toda LLM tem verificador em código na entrada e na saída. A máquina só recebe a leitura verificada.
- O extrator só traduz: atos do catálogo com trecho literal; nunca julgamento nem decisão; sem o histórico.
- Decisão de julgamento por sinais em três faixas (clara a favor, clara contra, ambígua → caminho seguro definido).
- O payload do narrador é orientação da máquina, nunca frase pronta; variáveis chegam resolvidas.
- Medir antes de escolher: modelo, prompt, embedding, reranker ou limiar só entram com critério escrito antes.

## Stack e estrutura (framework, seção 15.8)

- Python, `pytest` como suíte, Bandit na segurança do código e `requirements.txt` com versão fixa (`==`). Dependência nova entra no
  `requirements.txt` no mesmo commit em que entra no código.
- Na raiz: `CLAUDE.md`, `.claude/` (settings e hooks), `docs/plano-ativo.json`, `requirements.txt`, `.gitignore`,
  `.githooks/`, `.github/workflows/`, `.vscode/` e `tests/`. O `tests/test_arquitetura.py` confere.

## Comandos

```
python -m pip install -r requirements.txt   # dependências
python -m bandit -q -ll -r . -x ./tests,./.venv   # segurança do código (Bandit)
python -m pytest -q                            # verificação (precisa estar verde)
python .claude/hooks/trava.py conferir .       # plano e CLAUDE.md
git config core.hooksPath .githooks            # uma vez por clone: liga a trava do Git
```

## Segredos

- Nenhum `.env` no Git; só o `.env.example`, com os nomes. Chaves privadas só no cofre.
- O agente não lê `.env*`, não imprime variáveis de ambiente e não roda comando com segredo; quem roda é o responsável.

## Onde está o resto

- `docs/plano-ativo.json` — o plano e o estado de cada passo.
- `docs/historico.md` — decisões passadas, com data e prova.
- `docs/framework-chatbot.md` — o framework (cópia da versão oficial).
- `clientes/<slug>/` — Etapa 0 do cliente (fora do Git quando tiver dado real).
