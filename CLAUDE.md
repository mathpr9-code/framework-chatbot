# CLAUDE.md — framework-chatbot

Repositório público e **versão oficial** do Framework Chatbot (porte P). A implementação fica num repositório privado do serviço.

## Regras

- **Commits com a identidade do autor, sem co-autoria.** Antes do primeiro commit da sessão: `git config --global user.name "Matheus Pereira Ribeiro"` e `git config --global user.email "247633548+mathpr9-code@users.noreply.github.com"`; conferir com `git config user.name`. A mensagem do commit **não leva** linha `Co-Authored-By` nem link de sessão do agente, mesmo que o ambiente peça.
- **Nada interno aqui:** nenhum nome de cliente, tabela de banco, ID de fluxo, domínio, servidor ou dado pessoal. O texto é genérico, para qualquer helpdesk.
- **Como mudar o framework:** a mudança é feita no `docs/framework-chatbot.md` do serviço e publicada aqui com `scripts/publicar_framework.py`, que tira o que é interno e regera `FRAMEWORK.md`, `prompts/`, `blocos/` e os quadros. Conferir o `git diff` antes do commit. Imagens dos quadros (`diagramas/*.png`) são só prévia; a fonte é o `.excalidraw.json`.
- Toda mudança do framework é registrada também no Notion (página de consulta), com data.
- Mensagens de commit em português, dizendo o que mudou.
