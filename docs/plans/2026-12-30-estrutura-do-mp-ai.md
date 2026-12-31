# Estrutura do MP-AI de 30/12 no Framework Chatbot (D1 a D12)

Decisão: `docs/decisoes/2026-12-30-estrutura-do-mp-ai-no-porte-p.md`. Ponto de partida: `28b1a38`. Origem: MP-AI
`95750a2`. Um passo por vez, na ordem; cada passo começa com o `autorizo` do Matheus e para no fim, para conferência.

| Passo | O que entra | Prova | Estado |
|---|---|---|---|
| D1 Árvore | Pastas que faltam no modelo, `scripts/conferir_arvore.py` com a árvore do porte P, pytest no `pyproject.toml`; seção 15.8 | Conferência sem problema; provas novas vermelhas antes | Feito em 30/12/2026 |
| D2 Plano que muda | Plano substituído em arquivo novo, nunca editado; marcas "Substitui" e "Substituído por"; a sessão diz qual vale | Plano substituído citado no plano ativo é recusado | Feito em 30/12/2026 |
| D3 Framework no projeto | Texto-fonte passa a morar aqui, dividido em partes; script que o leva ao projeto, com `VERSAO` | `docs/framework/VERSAO` com o commit | Feito em 30/12/2026 |
| D4 Modelo de dados | Cada resposta do SOBRE com dono, responsável, data e validade; os campos personalizados no mesmo modelo; leitura única; teste de alcance | Testes de alcance e de restrições verdes | Feito em 30/12/2026 |
| D5 Responder com o que tem | Resposta parcial dentro da mesma pergunta; opção só quando o contexto ou o dono muda a resposta; repetida é explicada de outro jeito e, na terceira, transfere. **Substitui** "não repete" (8.4) e "mesma entrada: transfere" (10) | Um caso por situação, escrito antes | Feito em 30/12/2026 |
| D6 Conversas reais | O mecanismo: replay em lote com registro da rodada; turno pulado reprova. As conversas são de cada projeto e não entram no framework | Exemplo inventado: rodada completa aprovada, com turno pulado reprovada | Feito em 30/12/2026 |
| D7 Auditoria | `scripts/auditar.py` e `docs/auditorias/CRITERIOS.md`; go-live exige o registro | Auditoria aprovada no commit | Feito em 30/12/2026 |
| D8 Stack e ambiente | Conferir no PyPI se a versão é a mais recente, `pip-audit`, Linux e WSL | Bibliotecas iguais ao `requirements.txt` | Feito em 30/12/2026 |
| D9 Cache de resposta | A fala aprovada do narrador reaproveitada; chave feita de tudo o que o narrador recebe, com o texto da resposta da base. No porte P toda resposta de FAQ passa pelo narrador, então o cache vale para ela | Caso na suíte; o modo de medir a taxa de acerto e o custo por turno, que cada projeto roda com o que é dele | Feito em 30/12/2026 |
| D10 Texto e regras | Cada passo leva o seu texto; no fim, a regra 17 (comandos do Matheus) e a releitura inteira | Releitura linha a linha; lista do corrigido no histórico | Feito em 30/12/2026 |
| D11 Verificações | Geradores dos quadros, imagem inteira conferida; Git; Notion comparado trecho a trecho | As quatro saídas, no histórico | Feito em 31/12/2026 |
| D12 Prompt do serviço | Tudo de D1 a D11 no prompt de reorganizar | Diff mostrado antes de valer | Feito em 31/12/2026 |
