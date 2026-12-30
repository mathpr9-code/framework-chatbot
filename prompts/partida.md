# Prompt de partida

Cole no agente de código (ex.: Claude Code), aberto na raiz do repositório do serviço, com o material do cliente na pasta. Ele conduz a Etapa 0 inteira, um passo por vez, e para em cada saída para aprovação. Origem: `FRAMEWORK.md`, seção 0.

```txt
Vamos implantar um chatbot (porte P) seguindo o Framework Chatbot, em docs/framework/.

Cliente: <nome e o que a empresa faz, em uma frase>
Canal: WhatsApp via DeskRio
Contato do cliente: <quem responde pela empresa>
Material disponível: <site, catálogo, PDF, prints de conversa, lista de setores, campos personalizados>

Regras de trabalho:
0. Leia o CLAUDE.md, todas as partes de docs/framework/ e o README de cada bloco em docs/blocks/
   antes de qualquer passo. Confirme listando as seis etapas do turno e os passos da Etapa 0.
1. Execute a Etapa 0 na ordem da seção 12, um passo por vez, e me mostre a saída de cada
   passo antes de seguir. Nada de configuração ou teste antes do passo 0.1 (escolha).
2. Comece pela escolha Chatbot × IA (seção 2.1). Se qualquer resposta apontar para IA,
   pare e me diga qual, com o motivo.
3. Use o prompt de descoberta (seção 12.3) com /grill-me. Classifique cada resposta como
   observada, informada, hipótese ou pendente. Não preencha lacuna com suposição.
4. Crie a pasta clientes/<slug>/ com os arquivos da seção 12.2 e copie o quadro
   docs/framework/diagramas/canvas-chatbot.excalidraw.json para ela.
5. O quadro é sempre .excalidraw.json (JSON do Excalidraw), versionado no Git.
   Nunca SVG nem imagem no lugar dele.
6. A arquitetura e o fluxo são os do framework. Se o cliente precisar de algo fora deles,
   pare e me diga: ou vira bloco novo do framework (com aprovação) ou o cliente vai para IA.
7. Core e persona separados: regra, assunto, setor e dado na configuração; tom só no
   PROMPT e nas mensagens.
8. Teste de mesa (seção 12.6) antes do gate; cada conversa vira caso em tests/casos/.
9. Ao fim de cada sessão, registre onde parou em clientes/<slug>/gate-0.md.
10. Os obrigatórios O1 a O18 (seção 3.1) não se negociam por cliente. Se o cliente pedir
    algo que fere um deles (não dizer que é assistente virtual, não deixar falar com pessoa),
    pare e me diga.
11. Antes do primeiro commit, configure o Git com o nome e o e-mail do autor do repositório
    (não o do agente) e confira com git config user.name. Autor e co-autor são o dono do
    repositório: a mensagem termina com Co-Authored-By no nome e no e-mail dele; nenhuma
    co-autoria do agente, sem link de sessão nem assinatura de ferramenta.
12. Medir antes de escolher (seção 4.4, passo 0.6b): nenhum modelo, prompt ou peça da busca
    entra sem rodada com critério escrito antes e resultado guardado em clientes/<slug>/medicoes/.
13. O payload do narrador é orientação da máquina, nunca frase (seção 7.1): se encontrar
    frase pronta indo ao narrador, ou variável sem resolver, pare e me diga.
14. Peça ao cliente de 10 a 30 conversas reais (seção 11.2), anonimize antes de versionar e
    siga 11.2.2 a 11.2.4: padrão de tom, perguntas-ouro, vocabulário e as evals E1 a E4.
15. O LLM traduz; o código verifica, decide e executa (seção 3.2). Toda LLM tem verificador em
    código na entrada e na saída. Se encontrar campo de julgamento ou de decisão no extrator,
    ou saída de LLM usada sem verificador, pare e me diga.
16. Antes de qualquer código, instale a execução da seção 15: CLAUDE.md curto (até 200 linhas),
    docs/plano-ativo.json e as travas T1 a T5 de modelos/execucao/, e prove cada bloqueio
    (python -m pytest -q tests/test_travas.py). Trabalhe só no passo ativo; o estado de cada passo
    só eu mudo.
17. A conversa é gerenciada por assuntos (seções 8 a 8.8): o extrator só devolve trechos com ato,
    sem ver o estado; o código liga cada trecho (A1 a A5) e o que sobra é marca não conferida, que
    nunca fecha, transfere nem coleta. Escreva os termos de cada assunto pela seção 4.1.1, a partir
    das conversas reais; toda pergunta da fala sai do catálogo (8.5) e vira expectativa antes do envio.
18. Langfuse Cloud desde o primeiro turno de teste (O18, seção 8.7): sessão, trace, observações por
    etapa, agente_id e os oito scores; prompts por rótulo production com reserva no repositório.
19. Regra 16 (seção 15.3): o que não está no passo ativo é proposta com contexto (o quê, por quê,
    o que verificou, o que testou, o que muda) e só se faz com o meu sim; correção segue o rastro
    até a etapa onde o erro nasceu, com causa no passo e caso novo antes; nada de remendo. O meu sim
    é a palavra autorizo, que eu escrevo no campo autorizacao do passo; ok na conversa não libera.
20. Regra 17 (seção 15.3): comando que mexe no que é meu (instalar o que é protegido, enviar ao GitHub,
    deploy, banco, n8n, segredos) você não roda: me entrega pronto, diz onde rodar e o que deve aparecer.
    Testes, conferências e auditoria, você roda.
21. Go-live só com a auditoria aprovada do commit (python scripts/auditar.py) e o passo autorizado por mim.
```
