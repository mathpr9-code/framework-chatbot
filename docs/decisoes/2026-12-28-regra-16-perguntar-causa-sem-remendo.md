# Regra 16: perguntar com contexto, corrigir na causa, sem remendo — e tudo isso como trava

- **Data:** 28/12/2026
- **Quem decidiu:** Matheus Pereira Ribeiro
- **Origem:** framework de IA (MP-AI), commit `ad74bb6`, decisão `2026-12-28-regra-18-perguntar-causa-sem-remendo.md`.
  No porte P a regra é a **16**; a 15 continua sendo a das três camadas.

## Decisão

Entra no bloco "Regras do framework — uma por etapa" do `modelos/execucao/AGENTS.md` a regra 16. Ela é uma trava,
não um lembrete:

1. **Perguntar com contexto.** O que o agente de código for fazer fora do passo ativo é proposta antes de ser ação,
   e só se executa com o sim. Entram aqui: recomendação, refatoração, dependência, arquivo novo, mudança de abordagem,
   passo ou plano novo. A proposta traz o contexto inteiro:
   - o que pretende fazer;
   - por que esse caminho;
   - o que já verificou;
   - o que já testou;
   - o que muda.

   O campo `proposta` do passo (`o_que`, `por_que`, `verificado`, `testado`, `impacto`) registra isso no plano, além
   da conversa.
2. **Corrigir na causa, nunca o sintoma.** Toda correção segue o rastro do turno (registro do turno e trace no
   Langfuse) até a etapa onde o erro nasceu: uma das etapas 1 a 6 do turno, ou um dos passos 1 a 8 da máquina. No
   chatbot, um erro do narrador costuma nascer no Carregar contexto ou na orientação montada pela máquina. O caso é
   escrito nessa etapa, a correção é feita nela e a suíte inteira roda depois. Um passo `correcao` leva `causa`
   (`etapa`, `fronteira`, `rastro`) e exige caso novo ou alterado em `tests/casos/` ou em `tests/`.
3. **Código limpo, sem remendo.** São recusados:
   - `if` para um caso só;
   - `except` que engole erro;
   - valor fixo para passar teste;
   - ajuste de prompt para tapar erro de código.

   A máquina pega parte disso: o `ruff`, com as regras do `pyproject.toml`, e o teste de remendo (`TODO`, `FIXME`,
   `HACK`, `XXX`, workaround, gambiarra, `except …: pass` em `app/` e `src/`). O resto fica para a revisão do Matheus,
   e a proposta deixa isso visível.

**Como trava:** o `trava.py conferir-passo` roda no pre-commit (T3) e no CI (T5) e recusa o commit nos três casos, e
o pre-commit também roda o `ruff check`. Os bloqueios têm prova em `tests/test_travas.py`.

**Escolhas do porte P,** aprovadas pelo Matheus em 28/12/2026, no diagnóstico:
- o remendo é procurado em `app/` e em `src/`, nas que existirem;
- o caso da correção pode estar em `tests/casos/` ou em `tests/`;
- o quadro continua na v1.9, só com a menção à regra 16 na faixa de controle;
- a contagem desatualizada da seção 15.6 ("52 provas") e a ordem dos itens 6 e 7 da seção 0 são corrigidas junto.

## Por quê

A trava existe para o agente fazer o que foi planejado, não o que ele quer. Escrito só no texto ("proponha e espere a
aprovação", "corrigido na causa"), isso não segura: o agente recomenda e já executa, trata o sintoma onde o erro
apareceu, e o projeto acumula remendo até precisar ser regenerado. Com a regra em código, a permissão fica
registrada, a causa fica mapeada e o remendo é recusado antes do commit.

## O que muda

- **Texto do framework:** seção 0 ("Como usar") e seções 15.1, 15.2, 15.3 e 15.6.
- **Modelo de execução:** `AGENTS.md` (regra 16, "Como trabalhar", stack com ruff), `docs/plano-ativo.json`,
  `.claude/hooks/trava.py`, `.githooks/travas_git.py`, `.github/workflows/travas.yml`, `requirements.txt`,
  `pyproject.toml` e as provas.
- **Quadro da arquitetura:** a faixa de controle.
- **Fora daqui:** README, Notion e a página "Reorganizar as instruções de um projeto de chatbot".

Os chatbots já abertos, como o `mp-chatbot-service`, recebem a regra pelo prompt da página de reorganizar, como passo
próprio no plano ativo, depois do que já está em execução. Nenhum chatbot em produção muda antes de testado e
auditado.

## Complemento (28/12/2026, 18h29): o sim é a palavra `autorizo`, e o terminal não é furo

Decidido por Matheus Pereira Ribeiro. Origem: MP-AI, commit `771eeca`.

- **`autorizo`:** o passo ganha o campo `autorizacao` (`texto`, `por`, `em`). Sem a palavra `autorizo`, escrita pelo
  responsável, nada se edita nem se comita no passo. "Ok" na conversa não libera.
- **Terminal:** o comando que escreve passa pela mesma regra da edição. Antes, dava para escrever pelo terminal no
  `AGENTS.md`, em `docs/plans/`, em `.git/hooks` e em qualquer arquivo fora do passo.
- **Registro também depende do `autorizo`** (decisão do Matheus, 28/12/2026, 18h32: "tudo depende da minha
  permissão", igual ao MP-AI). Decisões, histórico, pendências e handoff dispensam estar na lista de arquivos do
  passo, mas não a palavra. A versão das 18h29 (`01f7f0c`) os deixava livres e foi corrigida no mesmo dia.
- **Diferença de implementação:** o `trava.py` separa o comando como o shell, em vez de procurar `>` e nomes no texto.
  O hook do MP-AI, testado antes, bloqueia o próprio commit com `Co-Authored-By: Nome <e-mail>` e bloqueia `2>/dev/null`.

## Complemento (28/12/2026, 18h47): a trava lê o comando, em Bash e em PowerShell

Autorizado por Matheus Pereira Ribeiro. Origem: MP-AI, commit `cd01356`.

- **Causa:** o hook do modelo só era chamado em `Bash` e nas ferramentas de edição, e parte da conferência ainda
  procurava texto. Dos 104 casos da prova do MP-AI, 38 passavam sem bloqueio (PowerShell inteiro, MCP, banco, HTTP,
  busca nas chaves) e 4 eram barrados à toa, entre eles o commit cuja mensagem cita `--no-verify`.
- **O que muda:** `.claude/hooks/leitor.py`, o mesmo leitor do MP-AI, separado da regra, que segue na `trava.py`;
  hooks em PowerShell, Monitor, MCP, Read, Grep e Glob; `ferramentas_permitidas` no passo; `comandos_proibidos` e
  `protegidos_do_projeto` no plano; `onFailure: "block"` em cada hook.
- **Regras próprias do porte P mantidas:** estados do passo, padrões de caminho e publicação só com o passo
  `autorizado`. A conferência de publicação passa a olhar o programa que roda, não a mensagem nem a leitura.
- **O que ficou mais rígido:** código embutido que escreve (`python -c`, heredoc de Python) e curinga em escrita são
  bloqueados mesmo dentro do passo; o código vai para um arquivo do passo.

## Complemento (28/12/2026, 18h52): todo `git push` é publicação, e o hook do commit vale no Windows

Autorizado por Matheus Pereira Ribeiro.

- **`git push`:** a regra só reconhecia a publicação quando o comando citava `main`; `git push` sozinho, estando na
  `main`, passava. Todo `git push`, em qualquer ramo, exige agora o passo no estado `autorizado`.
- **Fim de linha:** com `core.autocrlf=true`, padrão do Git no Windows, os hooks de `.githooks/` chegavam com CRLF e o
  shell não os rodava. O `.gitattributes` do modelo mantém LF, como no MP-AI.

## Complemento (28/12/2026, 19h02): a leitura que chega às chaves sem citar o nome

Autorizado por Matheus Pereira Ribeiro. Origem: MP-AI, commit `4905ae4`.

- **Bloqueia:** com um `.env.keys` na pasta, curinga (`Get-Content *`), lista da pasta lida por pipe ou laço e `find`
  com `cat` alcançavam as chaves sem citar o nome.
- **Libera:** `Get-Content arquivo | Select-String` era lido como busca na pasta, e os atalhos `gc` e `sls` não eram
  reconhecidos como leitura.
- **Só do porte P:** ler um arquivo com "deploy" no nome pelo PowerShell era tomado por publicação; leitura não é mais.
