# 💡 Chatbot: Uma Jornada de Desenvolvimento

Esta seção serve como um diário de bordo do projeto, detalhando os aprendizados, os desafios em andamento e a visão para o futuro.

---

## 🧠 Lições Aprendidas

A construção deste chatbot foi uma experiência rica em aprendizados práticos sobre a implementação de sistemas de IA conversacional.

-   **A Importância Crítica da Memória Conversacional**
    A evolução de um simples sistema de Pergunta e Resposta (Q&A) para um agente de conversação dinâmico revelou que o **gerenciamento de estado e memória** é um pilar central. O histórico da conversa não é apenas um recurso para melhorar a experiência do usuário, mas um requisito fundamental para gerar respostas coerentes e contextualmente relevantes.

-   **O Poder e a Sensibilidade do *Prompt Engineering***
    Ao definir a personalidade e o comportamento do agente, ficou claro que o ***prompt engineering*** é uma disciplina de precisão. Mudanças sutis na formulação do prompt inicial podem causar alterações drásticas no comportamento do agente, reforçando a necessidade de testes e iterações constantes para alcançar o resultado desejado.

---

## 🚧 Desafio em Foco: Atualização Contínua da Base de Conhecimento

O principal desafio técnico atual é a **criação de um pipeline automatizado para a ingestão de conhecimento**.

**Problema:** Como alimentar o banco de dados vetorial com informações novas (ex: posts de um blog) de forma contínua, sem degradar a performance ou a precisão das buscas e sem "poluir" a memória de curto prazo do agente?

**Objetivo:** Garantir que o conhecimento do chatbot seja sempre fresco, relevante e preciso, com mínima intervenção manual.

---

## 🗺️ Roadmap de Evolução

As próximas etapas visam transformar este projeto em uma solução mais robusta, escalável e com uma experiência de usuário de alta qualidade.

-   [ ] **Módulo de Ingestão Automatizada de Dados**
    -   **Descrição:** Desenvolver um script (ou *cron job*) que monitora fontes de dados (como um feed RSS de um blog), processa novos conteúdos (extração de texto, limpeza) e atualiza o banco de dados vetorial de forma incremental.

-   [ ] **Interface de Chat Moderna (*Single-Page Application*)**
    -   **Descrição:** Construir uma aplicação web dedicada para a interação com o chatbot utilizando um framework como **React** ou **Vue.js**.
    -   **Recursos Planejados:** Histórico de conversas navegável, indicadores de "digitando...", suporte para formatação de texto (Markdown) e um design limpo e profissional.

-   [ ] **Otimização da Busca Semântica**
    -   **Descrição:** Aprofundar a pesquisa em técnicas avançadas de ***chunking*** (divisão de texto). O objetivo é testar diferentes estratégias (ex: chunking recursivo, baseado em tokens) para melhorar a relevância dos trechos de texto recuperados pelo banco vetorial, resultando em respostas mais precisas.
