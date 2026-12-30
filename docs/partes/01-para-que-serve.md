> Parte do [Framework Chatbot](https://github.com/mathpr9-code/framework-chatbot). Gerada do `FRAMEWORK.md`, o documento único: edite lá, não aqui.

## 1. Para que serve

Desafogar o atendimento humano de clientes pequenos, que não precisam de uma IA completa. O chatbot faz quatro coisas, e só quatro:

1. **Recebe** o cliente com a voz da empresa.
2. **Tira dúvidas** sobre o negócio (endereço, telefone, horário, produtos, perguntas frequentes, passo a passo com vídeo) usando só as informações que o implantador colou na tela. Uma por uma: se a mensagem traz várias perguntas, cada uma é investigada sozinha; responde o que sabe e avisa o que não sabe.
3. **Coleta** os dados que o atendente humano precisaria pedir (CNPJ, nome, produto de interesse), gravando cada um num campo personalizado da Desk.
4. **Transfere** para o setor certo, ou para a pessoa que o cliente pediu pelo nome (`### USUARIOS`), com os dados preenchidos e uma nota interna resumindo a conversa — ou encerra, quando o cliente já foi atendido.

Ele **não tem integração com nada**: só sabe o que está no campo de prompt, e o núcleo de informação é o `### SOBRE A EMPRESA`. Todos os limites do que ele pode fazer (o que responde, para quem transfere, o que coleta) estão no campo de prompt. O que não está lá, ele não sabe: não inventa, avisa que não tem a informação e transfere.

Ele conversa, mas não raciocina sobre processos. Se o cliente precisa de algo além disso (consultar um sistema, negociar, resolver um problema com raciocínio), não é chatbot: é IA, porte M ou G.

