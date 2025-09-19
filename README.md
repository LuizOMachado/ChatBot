#Desafios, Aprendizados e Próximos Passos
 Aprendizado: A transição de um sistema de Q&A para um chat dinâmico me ensinou a importância do gerenciamento de estado e memória em aplicações de IA. O histórico não só melhora a experiência do usuário, como também é fundamental para respostas coerentes.

 Aprendizado: O prompt engineering se tornou ainda mais crítico ao definir uma personalidade. Pequenas mudanças no prompt podem alterar drasticamente o comportamento do agente.

 Desafio Atual: Meu principal desafio agora é encontrar uma forma automatizada de alimentar o banco de dados vetorial sem poluir a "memória" do agente. Ou seja, como adicionar novo conhecimento de forma contínua (ex: novos posts de um blog) sem degradar a performance ou a precisão das buscas, garantindo que o conhecimento seja sempre fresco e relevante.

#Ideias Futuras
 Desenvolver o sistema de alimentação automatizada: Criar um script (ou cron job) que periodicamente verifica por novo conteúdo, o processa e atualiza o banco vetorial.

 Construir uma interface gráfica de chat moderna (Single-Page Application): Desenvolver uma aplicação web dedicada para a interação com o chatbot, utilizando um framework como React ou Vue.js. O foco seria criar uma experiência de usuário fluida e profissional, com funcionalidades como histórico de conversas navegável, indicadores de "digitando..." e suporte para formatação de texto nas respostas.

 Explorar técnicas de "chunking" mais avançadas: Testar diferentes estratégias de divisão de texto para melhorar a qualidade dos resultados da busca vetorial.
