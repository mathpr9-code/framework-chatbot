> Parte do [Framework Chatbot](https://github.com/mathpr9-code/framework-chatbot). Gerada do `FRAMEWORK.md`, o documento único: edite lá, não aqui.

## 14. Maturidade e migração para IA

| Nível | O que existe |
|---|---|
| **P0** | Máquina + templates + suíte de conversas passando (hoje 26 casos), com os casos TUR-001 a TUR-010 e as medições da seção 4.4 registradas |
| **P1** | Primeiro cliente no ar via n8n, configuração em seções no campo de prompt |
| **P2** | Tela da Desk gravando a configuração e a tabela de respostas; nada colado à mão |
| **P3** | Três clientes rodando só por configuração; suíte com casos reais de produção |

**Migração para IA.** Depois do go-live, revise por mês: transferências por motivo, dúvidas fora da base e o teste de escolha (seção 2.1). Dúvida sem entrada que se repete vira entrada nova na tabela de respostas, nas informações do negócio. Se a entrada existia e a busca não a trouxe, a pergunta vira pergunta-ouro do cliente e a medição da busca roda de novo. Se o cliente passar a responder "sim" em alguma linha do teste, abre-se a Etapa 0 do framework de IA; a configuração do chatbot (assuntos, setores, dados, informações) é o ponto de partida da descoberta.

