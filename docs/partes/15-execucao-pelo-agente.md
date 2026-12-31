> Parte do [Framework Chatbot](https://github.com/mathpr9-code/framework-chatbot). Gerada do `FRAMEWORK.md`, o documento único: edite lá, não aqui.

## 15. Execução pelo agente de código: CLAUDE.md, plano ativo e travas (decisão de 04/12/2026)

**Por que.** Em vários projetos o agente de código fugiu do plano: mexeu em prompt para corrigir erro de arquitetura, abriu passo que ninguém aprovou, testou antes da hora, perguntou de novo o que já estava decidido. Escrever a regra no CLAUDE.md não bastou, porque o CLAUDE.md é contexto que o modelo lê, não trava que impede. A regra deste framework: **o CLAUDE.md orienta; as travas bloqueiam.** Nenhum projeto começa o código sem as duas coisas.

### 15.1 Organização das instruções: AGENTS.md, CLAUDE.md, regras, planos e decisões (revisto em 08/12/2026; nomes alinhados ao framework de IA em 09/12/2026)

**O problema que isto resolve.** Num projeto real o CLAUDE.md chegou a 2.338 linhas: planos, decisões, histórico,
pendências e regras, tudo junto. O agente lia o arquivo inteiro a cada sessão, as regras de hoje ficavam enterradas
nas de ontem, e ele fugiu do plano mais de uma vez. O erro é de arquitetura das instruções, não do modelo.

**O que a Anthropic documenta (guia de memória do Claude Code, conferido em 08/12/2026):**

- Mirar **menos de 200 linhas por CLAUDE.md**: arquivo longo consome contexto e reduz a obediência.
- **Importar não reduz o custo.** `@caminho` dentro do CLAUDE.md expande o arquivo importado na sessão (até quatro
  saltos); ajuda a organizar, mas o importado carrega junto. Quebrar o CLAUDE.md em arquivos importados **não**
  resolve as 2.338 linhas.
- **Regras por caminho:** `.claude/rules/*.md` com `paths:` no cabeçalho carregam só quando o agente mexe nos arquivos
  que casam; regra sem `paths:` carrega sempre.
- **CLAUDE.md é contexto, não configuração imposta.** Para impedir uma ação, hook (`PreToolUse`) e `permissions.deny`.
- **AGENTS.md:** é o arquivo de instruções que outros agentes (Codex, Cursor e outros) leem. O Claude Code lê o
  AGENTS.md sozinho só quando não há CLAUDE.md; havendo CLAUDE.md, a forma documentada de ter uma fonte só é o
  CLAUDE.md começar com `@AGENTS.md`. Um CLAUDE.md que só **diz em palavras** "leia o AGENTS.md" não basta: o agente
  só vê o arquivo se decidir abri-lo.

**Regra do framework: três camadas, cada informação no seu lugar.**

| Camada | Onde | Carrega | O que vai |
|---|---|---|---|
| 1. Regras de toda sessão | `AGENTS.md` (fonte única, para qualquer agente) | Sempre | Como trabalhar; o bloco **"Regras do framework — uma por etapa"** (uma linha por etapa do framework, com o arquivo que a prova); as regras do projeto, uma linha cada; stack, comandos, segredos e commits; no fim, o **mapa** de onde está cada coisa, com o link da página de Skills |
| | `CLAUDE.md` | Sempre | Primeira linha `@AGENTS.md`; abaixo, só o que é do Claude Code (hooks, regras por caminho) |
| 2. Regras de uma parte do código | `.claude/rules/<tema>.md` com `paths:` | Quando o agente mexe naqueles arquivos | `prompts.md` (aponta o material de Skills do modelo de cada papel, seção 4.2; medir antes), `maquina.md` (posição só pela tabela, verificadores, faixas em `config/faixas.yaml`), `testes.md` (erro vira caso, depuração), banco, fluxo |
| 3. Registro | `docs/plano-ativo.json` | Início da sessão (hook) e a cada edição (trava) | Passo ativo, arquivos permitidos, critério, estado, plano citado, `sempre_editaveis` |
| | `docs/plans/AAAA-MM-DD-<nome>.md` e `docs/plans/handoff.md` | Quando o agente abre | Texto inteiro de cada plano aprovado; plano que muda é substituído em arquivo novo (15.2); o handoff diz onde o trabalho parou e o que vem depois, atualizado ao fim de cada sessão |
| | `docs/decisoes/AAAA-MM-DD-<assunto>.md` | Quando o agente abre, antes de perguntar | Uma decisão do responsável por arquivo: data, quem, o quê, por quê, o que muda; a substituída aponta a nova |
| | `docs/architecture/decisions/` | Quando o agente abre | ADR: por que uma peça (modelo, prompt, embedding, reranker, limiar) foi escolhida, com a rodada de medição que sustenta |
| | `docs/historico.md`, `docs/pendencias.md` | Quando o agente abre | Passos concluídos com prova e instruções retiradas; o que está em aberto, com responsável |

- **Até 200 linhas somando o que carrega sempre:** CLAUDE.md, o AGENTS.md importado e as regras sem `paths:`.
- **O mapa é referência, não import.** A tabela "Onde está cada coisa" no fim do AGENTS.md cita os caminhos entre
  crases, sem `@`: o agente abre quando o assunto aparece, e nada disso pesa na sessão.
- **Toda decisão do responsável vai para `docs/decisoes/`** antes de qualquer execução que dependa dela; nunca para
  o AGENTS.md ou o CLAUDE.md, que só mudam quando uma **regra** muda.
- **Todo passo nasce com proposta** (regra 16, 28/12/2026): o passo novo entra no plano com `tipo` e `proposta` (o
  quê, por quê, o que foi verificado, o que foi testado, o que muda) e, se é correção, com `causa`. O agente escreve a
  proposta na conversa; o responsável aprova e grava no plano. Sem proposta, a T3 recusa o commit do passo. O passo nasce com `autorizacao` vazia; quem escreve `autorizo` é o responsável.
- **Proteções:** o AGENTS.md, o CLAUDE.md, os planos aprovados e o `plano-ativo.json` só o responsável muda (a T2
  bloqueia); decisões, histórico, pendências e handoff o agente registra em qualquer passo que tenha o `autorizo`, sem estar na lista de arquivos dele (campo `sempre_editaveis` do
  plano).
- **Os mesmos nomes do framework de IA** (`docs/plans/`, `handoff.md`, `docs/architecture/decisions/`,
  `config/faixas.yaml`, regras uma por etapa): quem trabalha num chatbot e numa IA encontra cada coisa no mesmo lugar.
- **A T4 confere** (`trava.py conferir`, também no CI): o AGENTS.md existe e é importado; as linhas que carregam
  sempre não passam de 200; cada import existe; cada caminho do mapa existe; o plano aprovado citado no
  `plano-ativo.json` existe e não foi substituído. Referência quebrada deixa a verificação vermelha.

**Projeto que já tem um CLAUDE.md grande (migração):** antes do próximo passo do plano, num passo próprio aprovado,
cada parte do arquivo vai para o seu lugar: regras de toda sessão para o AGENTS.md (enxutas), regras de uma parte do
código para `.claude/rules/`, cada plano para `docs/plans/`, cada escolha de peça medida para um ADR, cada decisão para `docs/decisoes/`, passos concluídos
para `docs/historico.md`, pendências para `docs/pendencias.md`. Nada se perde (o texto é movido, não resumido) e
nada se reescreve sem o responsável conferir. O plano em execução continua o mesmo; muda só onde ele mora. Na migração, o que conflita com o framework atual (modelo fora da dupla, temperatura, prefill, prompt sem o material de Skills, confiança do modelo como portão, saída sem codificação para o destino, instrução que manda corrigir onde o erro apareceu ou que deixa o agente recomendar e executar sem o sim) **não se corrige ali**: vira linha em `docs/pendencias.md` e passo próprio depois, com rodada de medição. O roteiro completo, com o prompt para colar no Claude Code, é material à parte, fora do framework.

### 15.2 Plano ativo em arquivo (`docs/plano-ativo.json`)

Cada passo tem: `id`, `titulo`, `tipo`, `proposta`, `arquivos_permitidos` (padrões de caminho), `criterio` (escrito antes), `evidencia` (o que o agente mostra ao terminar) e `estado`; o passo de correção tem também `causa`. Os campos da regra 16 (28/12/2026), descritos no bloco `campos_do_passo` do próprio plano:

| Campo | O que guarda | Quando |
|---|---|---|
| `tipo` | `construcao`, `correcao` ou `medicao` | Todo passo |
| `proposta` | `o_que` (o que vai ser feito), `por_que` (por que esse caminho e não outro), `verificado` (o que já se conferiu), `testado` (o que já se testou), `impacto` (o que muda no projeto) | Todo passo; é o registro de que o agente propôs com contexto |
| `autorizacao` | `texto` (a palavra `autorizo`), `por`, `em` | Todo passo; só o responsável escreve, porque o plano é protegido. Vazio, ou com outra palavra ("ok", "sim"), nada se edita nem se comita no passo |
| `ferramentas_permitidas` | Nomes das ferramentas que agem fora do repositório (MCP que muda, banco, n8n, envio por HTTP), com `*` se preciso | Opcional; sem listar, a T2 bloqueia |
| `causa` | `etapa` (onde o erro nasceu: etapa 1 a 6 do turno ou passo 1 a 8 da máquina), `fronteira` (F3, F4, F4b, F5, F8, F9), `rastro` (id do trace no Langfuse ou do registro do turno) | Passo `correcao`; o commit precisa trazer caso novo ou alterado em `tests/casos/` ou `tests/` |

O plano tem ainda `passo_ativo`, `verificacao` (o comando que precisa ficar verde), `exigem_autorizacao` (comandos de publicação), `exigem_auditoria` (comandos de go-live, que pedem também a auditoria do commit), `replay` (onde estão as conversas registradas e qual função é o núcleo, ou `null` quando não há), `comandos_proibidos` (textos que nenhum comando pode citar, como um script antigo de autorização), `protegidos_do_projeto` (arquivos que só o responsável muda, além dos da T2) e `mudancas` (cada troca de plano, com data, qual substituiu qual e quem aprovou).

**Estados de um passo:**

| Estado | Quer dizer | Quem muda |
|---|---|---|
| `planejado` | Aprovado no plano. Quando é o `passo_ativo`, o agente pode editar os arquivos dele | Responsável (estado e `passo_ativo`) |
| `implementado` | Código feito e testes unitários verdes | Responsável, ao ver a evidência |
| `validado` | Robustez, replay e estabilidade aprovados | Responsável, ao ver a evidência |
| `autorizado` | Auditoria aprovada, documentação atualizada e aprovação expressa para publicar | Responsável, ao ler o registro da auditoria |

Os estados são os mesmos do framework de IA (unificados em 09/12/2026). Só o responsável muda o estado e o `passo_ativo`; o agente mostra a evidência e para. Isso impede que testes verdes sejam lidos como autorização para publicar. Um passo ativo por vez; passo implementado só volta a ser editado se o responsável o devolver a `planejado`.

**Quando o plano muda (decisão de 30/12/2026).** Projeto real muda no meio. Sem regra para isso, o agente fica entre o plano antigo e o novo. **Plano que muda não é editado: é substituído.**

1. A decisão que motivou a mudança vai para `docs/decisoes/`, com data e motivo.
2. O plano novo vai para um arquivo novo em `docs/plans/`. No começo, a linha `Substitui:` traz o nome do antigo.
3. O antigo fica onde está, com a marca `Substituído por` e o nome do novo. Não é apagado: é o histórico.
4. O `plano-ativo.json` passa a apontar para o novo, e a troca é anotada em `mudancas`. Só o responsável muda esse arquivo.
5. As orientações que dependiam do plano antigo são substituídas do mesmo jeito.
6. No início de cada sessão, a trava diz ao agente qual plano vale e qual ele substitui. Se o plano ativo aponta um plano substituído, a sessão abre com a ordem de parar.

É mudança de plano: escopo, ordem, passo ou critério. Marcar o estado de um passo não é. A T4 recusa plano substituído como plano ativo, marca que aponta arquivo inexistente e plano antigo sem a marca. O que já estava em andamento e continua valendo não é reaberto: segue no plano novo. A regra vem do registro de decisão de arquitetura, em que a decisão superada é mantida e marcada ([Nygard, Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions); [Fowler, Architecture Decision Record](https://www.martinfowler.com/bliki/ArchitectureDecisionRecord.html)); as fontes foram conferidas no framework de IA em 30/12/2026.

### 15.3 As travas, a regra 16, a auditoria e a regra 17

| Trava | Onde | O que bloqueia |
|---|---|---|
| **T1** Plano ativo | `docs/plano-ativo.json` | É a fonte de cada trava: sem passo ativo no estado `planejado`, nada se edita; plano ilegível, tudo para |
| **T2** Hooks do Claude Code | `.claude/settings.json`, `.claude/hooks/trava.py` (a regra) e `.claude/hooks/leitor.py` (lê o comando) | Edição sem o `autorizo` no passo ou fora dos arquivos dele; qualquer edição no plano, no AGENTS.md, no CLAUDE.md, nas próprias travas e em `.git/`; o mesmo pelo terminal, em Bash, PowerShell e Monitor: comando que escreve passa pela mesma regra da edição; ferramenta que age fora do repositório (MCP que muda, banco, n8n, envio por HTTP) que não esteja em `ferramentas_permitidas` do passo; comandos que contornam trava (`--no-verify`, `git commit -n`, `core.hooksPath`, `disableAllHooks`, push forçado, `reset --hard`); `.env.keys` em comando, leitura ou busca, também quando o comando chega a ele sem citar o nome (curinga, lista da pasta, laço, `find`); publicação (todo `git push`, deploy) sem o passo `autorizado`; go-live (deploy) sem a auditoria aprovada do commit; escrita à mão em `docs/auditorias/` |
| **T3** Hooks do Git | `.githooks/` (`git config core.hooksPath .githooks`) | Commit com a verificação vermelha, com arquivo fora do passo, sem a linha `Passo: <id>` na mensagem, ou com co-autoria que não seja a do próprio autor (uma linha `Co-Authored-By` com o nome e o e-mail do autor; nenhuma do agente, sem link de sessão nem assinatura de ferramenta). Pela regra 16: `ruff check` sujo (regras no `pyproject.toml`); e, pelo `trava.py conferir-passo --staged`, passo ativo sem `proposta` completa ou sem o `autorizo`, passo `correcao` sem `causa` ou sem caso novo ou alterado em `tests/casos/` ou `tests/`, ou marcador de remendo (`TODO`, `FIXME`, `HACK`, `XXX`, workaround, gambiarra) ou `except …: pass` em `app/` ou `src/` |
| **T4** Testes das travas | `tests/test_travas.py` e `tests/test_comandos.py` | Prova, com a entrada real que o Claude Code manda ao hook, que cada trava bloqueia o que deve e deixa passar o resto; confere o plano e o tamanho do CLAUDE.md. Testes de arquitetura do projeto (por exemplo, nenhum campo de julgamento no schema do extrator) entram aqui também |
| **T5** CI no GitHub | `.github/workflows/travas.yml` | Repete a conferência, a regra 16 (com os arquivos do último commit), o `ruff` e os testes a cada push, fora do alcance do agente; com proteção de branch (quando o plano da conta permite), nada entra na principal com a T5 vermelha |

**Auditoria antes do go-live (decisão de 30/12/2026).** Cada conferência existia sozinha, e nada impedia publicar sem ter rodado todas. Agora é um comando só, `python scripts/auditar.py`, com os critérios em `docs/auditorias/CRITERIOS.md`:

- **O que confere:** tudo no commit; bibliotecas instaladas iguais ao `requirements.txt` e compatíveis entre si; nenhuma com vulnerabilidade conhecida (`pip-audit`); suíte inteira; `ruff`; Bandit; plano e instruções; passo ativo; árvore; teste de alcance de cada cliente (10.2); replay das conversas registradas (anexo 4.4.1 D).
- **Registro por commit.** Com tudo verde, grava `docs/auditorias/AAAA-MM-DD-<commit>.json`. Um item vermelho e nada é gravado. O comando não tem opção para pular item. O agente roda a auditoria, mas não escreve o registro à mão.
- **O go-live exige os dois:** a auditoria aprovada daquele commit e o passo `autorizado` pelo responsável, que o marca depois de ler o registro. Mudou um arquivo além dos registros e do plano, audita-se de novo.
- **Onde trava:** a T2 recusa ao agente os comandos de `exigem_auditoria`; e o script de deploy começa por `python3 scripts/auditar.py --conferir || exit 1`, que vale também para o responsável, no servidor. `--conferir` só usa o Python e o Git.
- **O que ela não prova:** o modelo, que se mede nas rodadas (seção 4.4), e o gate do cliente (12.7), que tem leitura humana.

**Regra central:** mudança de escopo, passo novo ou plano novo depende de aprovação do responsável e entra como plano substituto (15.2), anotado em `mudancas`. O agente propõe na conversa; não tem como editar o plano.

**Regra 16: perguntar com contexto, corrigir na causa, sem remendo (decisão de 28/12/2026).** Três coisas que estavam só no texto e não seguravam o agente passam a ser trava:

1. **Perguntar com contexto.** O agente não age fora do passo ativo sem propor: recomendação, refatoração, dependência, arquivo novo, mudança de abordagem, passo ou plano novo são proposta, com o quê, por quê, o que verificou, o que testou e o que muda, e só se executam com o sim. Objetividade não substitui contexto: sem o porquê, a recomendação fica confusa e a decisão sai errada. A proposta fica no plano, não só na conversa.
2. **Corrigir na causa, nunca o sintoma.** A correção começa no rastro do turno (registro do turno e trace no Langfuse) e termina na etapa onde o erro nasceu. No chatbot, o erro costuma aparecer numa etapa e nascer em outra: uma fala errada do narrador quase sempre vem do Carregar contexto ou da orientação que a máquina montou; uma transferência errada vem da ligação ou da guarda, não do n8n. O caso é escrito nessa etapa, a correção é feita nela e a suíte inteira roda depois.
3. **Código limpo, sem remendo.** Nenhum `if` para um caso, nenhum `except` que engole erro, nenhum valor fixo para passar teste, nenhum ajuste de prompt para tapar erro de código. O `ruff` e o teste de remendo pegam o que a máquina consegue pegar; o resto (um `if` para um caso, um valor fixo) é revisão do responsável, que a proposta torna visível.

A trava existe para o agente fazer o que foi planejado, não o que ele quer. Sem ela, o agente recomenda e já executa, trata o sintoma onde o erro apareceu, e o projeto acumula remendo até precisar ser regenerado.

**Regra 17: comando que é do responsável, o responsável roda (decisão de 30/12/2026).** O agente não roda por conta própria o comando que mexe no que é dele: instalar o que é protegido, enviar ao GitHub, deploy, banco, n8n e segredos. O agente:

1. entrega o comando pronto, completo, num bloco só para ele;
2. diz onde rodar: terminal do WSL, ou Git Bash quando for o caso;
3. diz o que deve aparecer e o que fazer se aparecer outra coisa;
4. espera a saída, que o responsável devolve, antes de seguir.

Testes, conferências e auditoria o agente roda, para provar o próprio trabalho antes de propor. O que já segura a regra: a T2 barra o protegido, o banco, o n8n, as chaves e o deploy, e só deixa enviar ao GitHub com o passo `autorizado`. Passo autorizado não é ordem de enviar: o envio é pedido pelo responsável.

**O sim é a palavra `autorizo`, e o terminal não é furo (28/12/2026).** "Ok" na conversa é ambíguo: pode ser resposta a outra coisa. A trava só aceita a palavra `autorizo`, escrita pelo responsável no campo `autorizacao` do passo ativo. O agente não consegue escrevê-la, porque o plano é protegido na edição e no terminal.

- **Comando que escreve é edição.** A trava lê o comando como o shell lê e tira dele os arquivos que seriam escritos: redirecionamento, `sed -i`, `tee`, `cp`, `mv`, `rm`, `touch`, `mkdir`, `truncate`, `chmod`, `find -delete`, `git rm` e `git checkout --`, heredoc, `bash -c`; no PowerShell, `Set-Content`, `Out-File`, `Remove-Item`, `Copy-Item` e os atalhos deles. Cada arquivo passa pela regra da edição.
- **Texto entre aspas não é escrita nem ordem.** `git commit -m "a -> b"`, a linha `Co-Authored-By: Nome <e-mail>`, `2>/dev/null` e a mensagem de commit que cita `--no-verify`, `.env.keys` ou deploy passam.
- **O que não dá para ler é bloqueado:** `rm "$ALVO"`, `xargs rm`, `git apply`, `git stash pop`, código embutido que escreve (`python -c`, `node -e`), comando codificado. O agente escreve o caminho por extenso ou põe o código num arquivo do passo.
- **Ferramenta externa é ação.** MCP que muda, banco, n8n e envio por HTTP só com o nome em `ferramentas_permitidas` do passo e com o `autorizo`; MCP que só lê passa.
- **Trava que cai bloqueia.** Cada hook tem `onFailure: "block"` no `settings.json`: se o Python faltar ou o script falhar, a ação não passa. Exige o Claude Code 2.1.295 ou mais novo.
- **Registro também depende do `autorizo`.** Decisões, histórico, pendências e handoff (`sempre_editaveis`) dispensam estar na lista de arquivos do passo, mas não dispensam a palavra do responsável. Sem ela, o agente mostra o texto da decisão na conversa; com ela, a decisão é a primeira coisa que ele escreve, antes da execução que depende dela.
- **O limite.** A trava confere o comando, não o que um programa faz por dentro: `python scripts/x.py` pode escrever em qualquer lugar. Quem pega isso é a T3, que recusa no commit todo arquivo fora do passo, e a revisão do responsável.

**Provas da regra 16** (em `tests/test_travas.py`, `tests/test_comandos.py` e `tests/test_arquitetura.py`):

| Caso | Resultado |
|---|---|
| Passo ativo com proposta incompleta | Commit recusado |
| Passo sem `autorizo` (vazio, "ok", "sim") | Edição e comando que escreve bloqueados, inclusive em registro; leitura passa; todo commit recusado; a sessão abre com o aviso |
| Terminal escrevendo em arquivo protegido (9 formas) ou fora do passo (18 formas) | Comando bloqueado |
| Bash, PowerShell, Monitor, MCP, banco, HTTP, chaves e contornos (156 casos, 142 deles da prova do framework de IA) | Bloqueia o que deve e libera o que deve |
| Terminal no escopo do passo, leitura e commit com `<e-mail>` (12 formas) | Comando passa |
| Plano substituído como plano ativo, ou plano antigo sem a marca | Conferência recusada; a sessão abre com a ordem de parar |
| Passo `correcao` sem causa e sem caso | Commit recusado, com as duas faltas |
| Passo `correcao` com causa mas sem caso em `tests/casos/` ou `tests/` | Commit recusado |
| Passo `correcao` com causa e caso novo | Commit aceito |
| `FIXME`, gambiarra ou `except …: pass` em `app/` | Commit recusado |
| `ruff` sujo (import não usado) | Commit recusado |
| O próprio modelo | `conferir-passo` e `ruff` limpos |

### 15.4 Outros controles do executor

- **Início de sessão (`SessionStart`):** a trava injeta no contexto o passo ativo, os arquivos permitidos, o critério e a evidência; se falta o `autorizo`, a primeira linha avisa que nada pode ser editado. O agente começa sabendo o que pode fazer, mesmo depois de compactar a conversa. Avisa também quando o ambiente não bate com o `requirements.txt` ou não é o Linux (seção 15.8).
- **Sincronia com o GitHub no início da sessão (08/12/2026):** a mesma trava roda `git fetch` e compara o local com o remoto. Local **atrás** → o primeiro aviso da sessão manda o agente avisar o responsável e propor sincronizar (`git stash`, `git pull`, `git stash pop`) antes de qualquer passo; commits locais **não enviados** → avisa o responsável: o `git push` é dele (regra 17); o agente só envia quando ele pede, e com o passo no estado `autorizado`. Só avisa: nunca bloqueia nem altera nada, e sem rede ou sem remoto diz que não conseguiu conferir. Motivo: num projeto real, a sessão do notebook ficou 29 commits à frente e 4 atrás do GitHub, e trabalhou com regras velhas sem saber; duas sessões no mesmo projeto, uma sem ver a outra.
- **Parada (`Stop`):** se houve mudança e a `verificacao` está vermelha, a trava devolve o agente ao trabalho com a saída do erro, em vez de deixá-lo encerrar dizendo que terminou.
- **Permissões negadas (`permissions.deny`):** segunda camada para leitura de `.env*` e edição do plano, do CLAUDE.md e das travas.
- **Commit rastreável:** cada commit cita o passo (`Passo: <id>`); o histórico do Git mostra o que foi feito em qual passo.
- **Commits no nome do responsável (09/12/2026, igual ao framework de IA):** autor, committer e co-autor são o dono do repositório; a mensagem termina com `Co-Authored-By: <nome> <e-mail>` dele, sem co-autoria do agente, link de sessão ou assinatura de ferramenta, no commit e no PR. A T3 recusa o que foge disso.
- **Revisão independente antes de `validado`** (recomendado em passo grande): um agente com contexto limpo compara o diff com o critério do passo, sem ter visto a construção.

### 15.5 Cuidados para a trava não falhar sem ninguém ver

1. **Código de saída 2 bloqueia; o código 1 não bloqueia nada.** No hook do Claude Code, use 2 (ou `permissionDecision: "deny"`). No hook do Git, qualquer código diferente de 0 recusa o commit.
2. **Falha fechada.** Se a trava não consegue ler o plano ou a entrada, ela bloqueia. Trava que libera quando quebra não é trava.
3. **Prove cada bloqueio** (T4) ao instalar e de novo a cada atualização do Claude Code: já houve relato de hook que mostrava o erro e deixava o comando rodar.
4. **Onde vale:** os hooks rodam no Claude Code (terminal e extensões de IDE); fora dele, só a T3 e a T5 seguram.
5. **O hook do Git não vai junto com o clone** (precisa de `core.hooksPath` uma vez por clone) e se contorna com `--no-verify`. Por isso a T2 barra `--no-verify` e a T5 repete tudo no GitHub.
6. **Stop sem laço:** a trava de parada lê `stop_hook_active` e deixa o agente parar na segunda vez; sem isso, ele roda para sempre.
7. **Escrita pelo shell:** a T2 lê o comando, em Bash e em PowerShell, e bloqueia o que não consegue ler. O que um programa faz por dentro ela não vê; a T3, a T4 e a T5 existem para isso.
8. **Python puro:** as travas usam só a biblioteca padrão do Python, para rodar igual no Linux, no WSL e no CI, sem `jq` nem bash.
9. **As travas se protegem:** `.claude/` (inclusive o `settings.local.json`), `.githooks/` e `.github/workflows/` são áreas protegidas, e edição fora do projeto (configuração do usuário) não casa com nenhum passo.

### 15.6 Modelos prontos

Ficam em `modelos/execucao/` no repositório público do framework: `AGENTS.md`, `CLAUDE.md`, `.claude/rules/` (prompts, máquina, testes), `docs/plans/` (com `handoff.md`), `docs/decisoes/`, `docs/architecture/decisions/`, `docs/historico.md`, `docs/pendencias.md`, `docs/plano-ativo.json`, `config/faixas.yaml`, `.claude/settings.json`, `.claude/hooks/trava.py`, `.claude/hooks/leitor.py`, `.githooks/`, `.github/workflows/travas.yml`, `tests/test_travas.py`, `tests/test_comandos.py` e `tests/test_arquitetura.py` (422 provas ao todo), `scripts/conferir_arvore.py`, `scripts/trazer_framework.py`, a base do cliente (`app/base.py`, `db/migrations/`, `docs/data/modelo.md`, `tests/test_base.py`; seção 10.2), o Investigar (`app/investigar.py`, `tests/test_investigar.py`, `tests/casos/investigar/`; seção 8.4), o replay em lote (`scripts/replay.py`, `docs/evals/FORMATO.md`, `tests/test_replay.py`; anexo 4.4.1 D), a auditoria (`scripts/auditar.py`, `docs/auditorias/CRITERIOS.md`, `tests/test_auditar.py`; seção 15.3), o cache da fala (`app/cache.py`, `tests/test_cache.py`; seção 7.2), as pastas da árvore (seção 15.8), `requirements.txt`, `pyproject.toml` (`pytest` e regras do `ruff`), `.gitignore`, `.gitattributes`, `.vscode/` e o README de instalação. Copia-se para a raiz do projeto e ajusta-se o CLAUDE.md e o plano.

**Fontes (conferidas em 04/12/2026):** documentação de hooks e de memória do Claude Code (Anthropic): o hook `PreToolUse` que devolve "deny" bloqueia a ação e mostra o motivo ao modelo; o hook roda antes da conferência de permissões, então vale mesmo com as permissões desligadas; o `Stop` com `decision: "block"` impede o agente de parar; o CLAUDE.md deve ficar abaixo de 200 linhas. Relato público de hook que não bloqueou (repositório do Claude Code, issue 23284). Consultado em 28/12/2026: [hooks](https://code.claude.com/docs/en/hooks) (código 2 bloqueia; `onFailure: "block"` a partir da versão 2.1.295) e [permissões](https://code.claude.com/docs/en/permissions).

### 15.7 Depurar a máquina e os testes (VS Code, decisão de 04/12/2026)

A máquina, os verificadores e as travas são Python, e a suíte é `pytest`. Quando um teste falha ou a máquina decide
errado, a causa se acha **parando o código na linha e olhando o estado**, não lendo a saída e adivinhando.

- **Ferramentas, iguais em todo projeto:** extensão **Python** (ms-python.python), que traz o painel **Testes** do VS
  Code rodando o `pytest`; extensão **Python Debugger** (ms-python.debugpy), para parar o código na linha; e extensão
  **Bandit** (pycqa.bandit-pycqa), que marca no editor os riscos de segurança do código Python (comando montado com
  `shell=True`, `eval`, segredo escrito no código, `pickle`, requisição sem tempo-limite). O modelo `.vscode/` (em
  `modelos/execucao/`) já liga o `pytest` no painel, recomenda as três extensões e traz três configurações de
  depuração: o arquivo aberto, o teste em que o cursor está e um caso da suíte. O Django não entra: o chatbot não é
  aplicação web.
- **Ordem, quando algo falha:**
  1. o erro vira caso da suíte (`tests/casos/`) que reproduz o turno, com a saída real do modelo;
  2. o responsável roda esse teste no painel Testes com **Depurar teste**, com ponto de parada na decisão suspeita
     (verificador, `decidir`, tabela de transições) e confere a leitura verificada, o estado e o evento;
  3. a correção vai na máquina, no verificador ou no template, nunca na configuração do cliente;
  4. o teste passa e a suíte inteira fica verde antes do commit.
- **O que o agente faz:** ele não opera o depurador do VS Code, porque o terminal dele não é interativo. Ele roda
  `python -m pytest <teste> -x -l --tb=long` (para no primeiro erro e mostra as variáveis locais) e, ao relatar a
  falha, entrega o teste que falhou, **o arquivo e a linha onde pôr o ponto de parada** e as variáveis a conferir. A
  depuração passo a passo é do responsável.
- **Nenhum `breakpoint()` ou `pdb` fica no código:** a T4 (testes de arquitetura) procura e falha se achar.
- **Bandit também no CI:** `python -m bandit -q -ll -r . -x ./tests,./.venv` roda na T5; achado de severidade média
  ou alta deixa o job vermelho. Corrige-se o código; `# nosec` só com o motivo escrito na mesma linha e aprovação do
  responsável. (Na primeira passada, o Bandit achou nas próprias travas a verificação rodando com `shell=True`; ela
  passou a rodar sem shell.)

### 15.8 Stack e estrutura padrão do repositório (decisão de 04/12/2026; árvore de 30/12/2026)

Todo projeto feito com este framework tem a mesma base, para que qualquer pessoa (ou agente) abra qualquer repositório e
saiba onde está cada coisa.

| Peça | Regra |
|---|---|
| **Python** | Linguagem da máquina, dos verificadores, das travas e dos scripts |
| **pytest** | Suíte obrigatória: casos do turno, verificadores, travas (T4) e arquitetura. Verde antes de todo commit |
| **Bandit** | Análise de segurança do código Python, no editor (extensão) e no CI (T5) |
| **ruff** | Código limpo (regra 16), com as regras fixadas no `pyproject.toml`, iguais às do framework de IA; no pre-commit (T3) e no CI (T5) |
| **`requirements.txt`** | Sempre presente, com versão fixa (`==`) em cada dependência; `pytest`, `bandit`, `ruff` e `pip-audit` (vulnerabilidade conhecida, na auditoria) sempre estão nele. Dependência nova entra no mesmo commit em que entra no código. O CI instala dele |
| **`AGENTS.md`** e **`CLAUDE.md`** | Na raiz: o AGENTS.md com as regras de toda sessão e o mapa; o CLAUDE.md com `@AGENTS.md` na primeira linha. Juntos, até 200 linhas (15.1) |
| **`docs/plans/`**, **`docs/decisoes/`**, **`docs/architecture/decisions/`**, **`docs/historico.md`**, **`docs/pendencias.md`** | Planos aprovados e handoff, decisões, ADR, passos concluídos e o que está em aberto (15.1) |
| **`config/faixas.yaml`** | Limiares das três faixas por campo (3.3), calibrados e versionados |
| **`.claude/`** | `settings.json` (permissões negadas e hooks) e `hooks/trava.py`, versionados; o `settings.local.json` é pessoal e fica fora do Git |
| **`docs/plano-ativo.json`** | O plano em execução (15.2) |
| **`.githooks/`** e **`.github/workflows/`** | As travas T3 e T5 |
| **`.vscode/`** | `pytest` no painel Testes, extensões recomendadas (Python, Python Debugger, Bandit e WSL) e configurações de depuração (15.7) |
| **`.gitattributes`** | Fim de linha LF nos `.githooks/`: no Windows o Git trocaria para CRLF, e o shell não rodaria a trava do commit |
| **`.gitignore`** | `.env*` fora (menos o `.env.example`), `.claude/settings.local.json`, `.venv/`, caches e `logs/` |
| **`tests/`** | `test_travas.py`, `test_comandos.py`, `test_arquitetura.py` e a suíte do projeto (`tests/casos/`) |
| **`pyproject.toml`** | Configuração única do `pytest` e as regras do `ruff`. `pytest.ini` ao lado dele é recusado: ele vence, mesmo vazio, e a configuração do `pyproject.toml` deixa de valer, com um aviso só no cabeçalho, que o `-q` esconde ([pytest, Configuration](https://docs.pytest.org/en/stable/reference/customize.html)) |

**Versão mais recente, fixada (decisão de 30/12/2026).** Antes de fixar ou manter uma versão, confere-se no PyPI se ela é a mais recente (`python -m pip list --outdated`); depois, a suíte e a auditoria com ela instalada. Versão velha é onde a vulnerabilidade conhecida fica. Em 30/12/2026, no modelo: [pytest](https://pypi.org/project/pytest/) 9.2.0, [bandit](https://pypi.org/project/bandit/) 1.9.4, [ruff](https://pypi.org/project/ruff/) 0.17.8 e [pip-audit](https://pypi.org/project/pip-audit/) 2.10.1. Biblioteca nova publicada depois não reprova a auditoria: atualizar é passo do plano, com a suíte antes e depois.

**O ambiente de trabalho é o Linux (decisão de 30/12/2026).** É onde o serviço roda, e as travas, os scripts e a auditoria são conferidos nele. No Windows, trabalha-se dentro do WSL 2, instalado com `wsl --install`:

- **O projeto fica na pasta do Linux** (`/home/<usuário>/<projeto>`), não em `/mnt/c/`. A Microsoft recomenda guardar os arquivos no mesmo sistema das ferramentas que mexem neles ([Working across Windows and Linux file systems](https://learn.microsoft.com/en-us/windows/wsl/filesystems)).
- **Tudo roda lá:** Git, Python, `pytest`, auditoria e o Claude Code, aberto no terminal do WSL ([Claude Code, setup](https://code.claude.com/docs/en/setup)). O VS Code abre a pasta com a extensão WSL.
- **Um `.venv` por projeto,** ativado antes de abrir o Claude Code: `python3 -m venv .venv && source .venv/bin/activate`. Os hooks chamam `python3`, que existe em todo Linux; `python`, no Ubuntu, só existe com o `.venv` ativo.
- **O início da sessão avisa** se as bibliotecas não batem com o `requirements.txt`, se o projeto está em `/mnt/` ou se a sessão roda no Windows. Só avisa; quem reprova é a auditoria.
- A trava continua lendo comando em PowerShell, para o caso de alguém abrir o projeto fora do WSL.

O `tests/test_arquitetura.py` confere a estrutura, as versões fixas do `requirements.txt` e o `.gitignore`; faltou uma
peça, o teste falha no notebook e no CI.

**A árvore do projeto (decisão de 30/12/2026).** Cada coisa tem um lugar, e nada fica fora dele: pasta de rascunho, cópia
de segurança e arquivo solto são onde o remendo se esconde. É a árvore do framework de IA, com as pastas do porte P:

```txt
<projeto>/
├── AGENTS.md, CLAUDE.md, README.md     instruções e apresentação
├── requirements.txt, pyproject.toml    versões fixas; pytest e ruff
├── .gitignore, .gitattributes, .env.example
├── .claude/, .githooks/, .github/, .vscode/   travas, CI e editor
├── app/                                a máquina (src/ no framework de IA)
├── clientes/<slug>/                    Etapa 0 de cada cliente (seção 12.2)
├── config/faixas.yaml                  limiares das três faixas
├── db/migrations/                      SQL numerado; migração aplicada não é editada
├── deploy/, Dockerfile, docker-compose*.yml, .dockerignore
├── docs/
│   ├── plano-ativo.json, historico.md, pendencias.md
│   ├── plans/, decisoes/, architecture/, blocks/, contratos/, agents/
│   ├── data/                           modelo de dados
│   ├── evals/                          FORMATO.md; rodadas/: registro de cada rodada de medição e de replay
│   ├── auditorias/                     CRITERIOS.md e o registro de cada auditoria aprovada, por commit
│   └── framework/                      o framework, para consulta
├── scripts/
└── tests/casos/                        a suíte de erros (tests/error_suite/cases/ no framework de IA)
```

- `python scripts/conferir_arvore.py` recusa: arquivo ou pasta fora da árvore, em `docs/` também; pasta obrigatória sem
  arquivo versionado (o Git não leva pasta vazia, então ela leva um `.gitkeep`); `.gitignore` sem `.venv`; e `pytest.ini`
  ao lado do `pyproject.toml`. Olha só o que o Git versiona. Roda dentro do `pytest`, no commit e no CI.
- O que é só de um projeto entra em `arvore_do_projeto`, no `docs/plano-ativo.json`, que só o responsável muda.
- **O framework dentro do projeto (decisão de 30/12/2026).** O texto-fonte mora num lugar só, o repositório
  `framework-chatbot`. O projeto recebe a cópia inteira em `docs/framework/`: as partes do texto, uma por seção, os READMEs
  dos blocos e os quadros. `docs/framework/VERSAO` diz de qual commit ela veio.
  - `python scripts/trazer_framework.py <pasta do clone>` traz ou atualiza a cópia. Quem roda é o responsável: a pasta é
    protegida pela T2. Clone com mudança sem commit é recusado, porque a versão não corresponderia ao conteúdo.
  - A cópia não se edita. `VERSAO` guarda a soma do conteúdo, e `--conferir`, que roda dentro do `pytest`, recusa projeto
    sem a cópia, cópia sem versão e cópia mudada à mão.
  - É consulta, não instrução de toda sessão: o agente abre só a parte do assunto. O começo da sessão diz a versão.
  - O que é da implementação (nomes de nós, tabelas, estado de cada bloco) fica nos documentos do projeto, como
    `docs/blocks/` e `docs/architecture/`, nunca na cópia.
- **Projeto aberto:** a árvore vem antes de qualquer melhoria, num passo próprio, com a suíte igual antes e depois.
