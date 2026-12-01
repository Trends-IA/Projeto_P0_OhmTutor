# OhmTutor

### Tutor Inteligente para Aprendizagem da Lei de Ohm

## 1. Apresentação

O OhmTutor é um agente educativo baseado em Inteligência Artificial, concebido para apoiar a aprendizagem da Lei de Ohm através de uma abordagem pedagógica socrática.

O sistema procura promover o raciocínio científico, identificar dificuldades de aprendizagem e orientar o estudante por meio de interações adaptativas. Em vez de fornecer imediatamente as respostas, o tutor procura estimular a reflexão e a construção progressiva do conhecimento.

## 2. Objetivos do Projeto

- Desenvolver um tutor inteligente para o ensino da Física.
- Implementar um diálogo pedagógico baseado na abordagem socrática.
- Analisar as respostas dos estudantes.
- Identificar dificuldades e possíveis erros conceptuais.
- Formular perguntas adaptadas ao raciocínio apresentado pelo estudante.
- Integrar diferentes provedores de modelos de linguagem (LLM).
- Implementar mecanismos de recuperação de informação para fundamentar as interações nos conteúdos de referência.

## 3. Funcionalidades

- Interação conversacional com estudantes.
- Identificação do estudante e gestão de sessões.
- Análise das respostas apresentadas.
- Geração de feedback pedagógico.
- Formulação adaptativa de perguntas socráticas.
- Recuperação de informação através de RAG (Retrieval-Augmented Generation).
- Geração e utilização de embeddings.
- Registo e consulta do histórico de interações.
- Suporte a diferentes provedores de Inteligência Artificial.

## 4. Arquitetura Tecnológica

### 4.1. Tecnologias principais

- **Python:** linguagem de programação.
- **Flask:** implementação da aplicação web.
- **SQLite:** armazenamento de sessões e interações.
- **FAISS:** indexação e recuperação de vetores.
- **HTML, CSS e JavaScript:** interface conversacional.
- **LLM:** geração de texto, análise de respostas e feedback pedagógico.
- **RAG:** recuperação de informação para fundamentação das respostas.

### 4.2. Provedores de Inteligência Artificial

O projeto contempla os seguintes provedores:

- Google Gemini.
- OpenAI.
- Ollama, mantido no código para testes e comparação.

A configuração atual da geração de texto utiliza Gemini e OpenAI, com seleção automática ou manual.

### 4.3. Modos de operação

**Geração de texto:**

- `AUTO`: tenta os provedores pela ordem definida em `LLM_FALLBACK_ORDER`.
- `MANUAL`: utiliza exclusivamente o provedor definido em `LLM_PROVIDER`.

**Embeddings:**

A configuração dos embeddings é independente da geração de texto, permitindo selecionar o provedor e o modelo através das variáveis de ambiente específicas.

## 5. Estrutura do Projeto

```text
Projeto_P0/
│
├── app.py
├── README.md
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
│
├── data/
│   ├── lei_de_ohm.pdf
│   ├── embeddings_lei_ohm.json
│   └── indice_faiss.bin
│
├── docs/
│   ├── apresentacao_P0.md
│   ├── arquitetura.md
│   ├── configuracao.md
│   ├── documentacao_tecnica.md
│   └── testes.md
│
├── notebooks/
│
├── src/
│   ├── client.py
│   ├── document_processing.py
│   ├── embeddings.py
│   ├── generation.py
│   ├── registro_interacoes.py
│   ├── retrieval.py
│   └── tutorOhm.py
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── chat.js
│
├── templates/
│   └── index.html
│
└── tests/
```

*Nota: a estrutura apresentada representa os principais componentes do projeto. Ficheiros de configuração local, bases de dados operacionais, caches, credenciais e backups não fazem parte da estrutura versionada.*

## 6. Instalação e Execução

Os procedimentos de instalação, configuração das variáveis de ambiente e execução da aplicação encontram-se no documento:

- [Configuração e instalação](docs/configuracao.md)

## 7. Documentação

A documentação do projeto está organizada nos seguintes documentos:

- **Apresentação do Projeto P0:** descrição geral, objetivos e funcionalidades do OhmTutor.
- **Arquitetura do sistema:** organização dos componentes e funcionamento da solução.
- **Configuração e instalação:** requisitos, dependências, variáveis de ambiente e execução.
- **Documentação técnica:** descrição dos módulos e dos principais componentes implementados.
- **Testes:** procedimentos de teste, cobertura funcional e resultados obtidos.

## 8. Estado do Desenvolvimento

O OhmTutor encontra-se em desenvolvimento no âmbito do Projeto P0 da formação em Inteligência Artificial.

A versão atual integra os principais componentes necessários ao funcionamento do tutor, incluindo:

- Processamento de documentos;
- Geração e armazenamento de embeddings;
- Recuperação de informação através de FAISS;
- Integração com provedores de modelos de linguagem;
- Análise das respostas dos estudantes;
- Geração de feedback pedagógico;
- Gestão de sessões e registo de interações;
- Tratamento de falhas e indisponibilidade dos serviços LLM.

A suite de testes automatizados apresenta **129 testes aprovados**, de acordo com a última execução realizada em 1 de dezembro de 2026.

As próximas etapas estarão orientadas para o aperfeiçoamento da abordagem pedagógica socrática, a evolução da autonomia do tutor na formulação de perguntas adaptativas e a melhoria da experiência de interação com os estudantes.

## 9. Autor

Projeto desenvolvido no âmbito da formação em Inteligência Artificial, com foco na aplicação de agentes inteligentes ao ensino e à aprendizagem da Física.