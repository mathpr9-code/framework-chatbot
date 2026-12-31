# Quadros gerados por script, e o Notion comparado trecho a trecho

**Data:** 31/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro (`autorizo D11`, 12h21)
**Origem:** MP-AI, `scripts/diagramas/`

## Decisão

1. Os dois quadros são gerados por `scripts/diagramas/`. O `.excalidraw.json` continua sendo o que se abre, copia e preenche; neste repositório,
   ninguém o edita à mão.
2. O gerador recusa texto fora da caixa e caixa em cima de outra. A suíte confere que o quadro versionado é o que o script desenha.
3. A imagem inteira é olhada a cada mudança.

## Por quê

Editado à mão, o fluxo tinha um post-it cobrindo o bloco Falha, texto fora de três caixas e a legenda em cima da Saída. Ninguém viu, porque a
conferência era no JSON.

## Diferenças para o MP-AI

- A largura do texto é medida letra a letra, e não por média: é o que permite recusar texto fora da caixa.
- O texto fica preso à caixa, porque o cliente preenche o quadro no Excalidraw.

## Notion

As seções de novembro (0.1 a 0.11) se diziam vigentes e descreviam o chatbot antigo. Foram alinhadas ao texto da 2.14; o que é registro ficou,
marcado como substituído. O Git continua sendo a versão oficial.
