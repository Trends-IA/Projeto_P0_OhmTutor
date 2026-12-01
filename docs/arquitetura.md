# Arquitetura e Fluxo de Funcionamento do OhmTutor

## 1. Visão geral da arquitetura

O OhmTutor adota uma arquitetura modular, desenvolvida em Python, na qual os diferentes componentes desempenham responsabilidades específicas no processo de interação pedagógica com o estudante.

A aplicação utiliza Flask como estrutura para disponibilizar a interface web e gerir as interações. O processamento pedagógico é apoiado por módulos responsáveis pela análise das respostas, recuperação de informação, geração de texto e gestão dos registos das interações.

A arquitetura integra mecanismos de Retrieval-Augmented Generation (RAG), que permitem recuperar informação relevante dos materiais de referência sobre a Lei de Ohm e utilizá-la como contexto para apoiar as respostas geradas pelo modelo de linguagem.

A geração de texto e a produção de embeddings são configuradas de forma independente, permitindo selecionar diferentes provedores de Inteligência Artificial.

## 2. Componentes principais

### 2.1. Aplicação web

O ficheiro `app.py` constitui o ponto de entrada da aplicação. Utiliza Flask para disponibilizar a interface web e encaminhar as interações entre o estudante e os componentes internos do tutor.

A interface é construída com HTML, CSS e JavaScript, permitindo a comunicação conversacional entre o estudante e o OhmTutor.

### 2.2. Núcleo de processamento pedagógico

O módulo `tutorOhm.py` concentra a lógica de interação do tutor. Entre as suas responsabilidades encontram-se o início do processo de aprendizagem, o processamento das respostas dos estudantes e a coordenação das operações necessárias à continuidade do diálogo pedagógico.

O tutor utiliza as respostas anteriores e o contexto recuperado para apoiar a formulação de novas perguntas, procurando manter uma abordagem socrática e adaptativa.

### 2.3. Processamento documental

O módulo `document_processing.py` é responsável pelo processamento dos documentos utilizados como materiais de referência.

Este componente participa na preparação dos conteúdos que serão utilizados posteriormente pelos mecanismos de geração de embeddings e recuperação de informação.

### 2.4. Geração de embeddings

O módulo `embeddings.py` implementa os mecanismos de geração de representações vetoriais dos conteúdos.

Os embeddings permitem representar semanticamente os segmentos dos documentos, possibilitando a recuperação de informação relevante para as interações com o estudante.

### 2.5. Recuperação de informação

O módulo `retrieval.py` implementa os mecanismos de recuperação de informação.

Através da indexação vetorial com FAISS, o sistema procura identificar segmentos dos materiais de referência relacionados com o contexto da interação ou com a resposta apresentada pelo estudante.

A informação recuperada pode ser utilizada para contextualizar a geração de texto.

### 2.6. Geração de texto e integração com LLM

O módulo `generation.py` é responsável pela preparação e execução das operações de geração de texto utilizadas pelo tutor.

A comunicação com os diferentes provedores de modelos de linguagem é organizada através do módulo `client.py`, que permite gerir a seleção do provedor e os mecanismos de fallback configurados.

O sistema contempla os provedores Google Gemini, OpenAI e Ollama, mantendo a possibilidade de utilização deste último para testes e comparação.

### 2.7. Registo das interações

O módulo `registro_interacoes.py` trata do registo das interações realizadas durante as sessões de aprendizagem.

A persistência dos dados é realizada através de SQLite, permitindo armazenar informações relacionadas com as sessões e as interações dos estudantes.

## 3. Fluxo de funcionamento

O funcionamento do OhmTutor pode ser compreendido através das seguintes etapas:

1. **Início da interação:** o estudante acede à aplicação web e inicia uma sessão de aprendizagem.
2. **Identificação do estudante:** o sistema conduz o processo de identificação necessário à sessão.
3. **Preparação do contexto:** o tutor utiliza os mecanismos de recuperação de informação para obter conteúdos relevantes dos materiais de referência.
4. **Formulação da pergunta inicial:** o modelo de linguagem recebe o contexto necessário e gera uma pergunta para iniciar o diálogo pedagógico.
5. **Receção da resposta:** o estudante apresenta a sua resposta através da interface conversacional.
6. **Análise da resposta:** o tutor processa a resposta, considerando o contexto pedagógico e a informação disponível.
7. **Geração de feedback:** o modelo de linguagem produz uma intervenção pedagógica adequada à resposta apresentada.
8. **Formulação da pergunta seguinte:** o tutor gera uma nova pergunta adaptada ao raciocínio demonstrado pelo estudante.
9. **Registo da interação:** as informações relevantes da interação são armazenadas na base de dados.
10. **Continuidade da aprendizagem:** o processo repete-se, permitindo desenvolver um diálogo progressivo e adaptativo.

## 4. Fluxo de interação pedagógica

A interação do OhmTutor segue uma abordagem socrática. O agente não se limita a apresentar respostas ou soluções prontas, mas procura orientar o estudante através de perguntas que estimulem a reflexão.

As perguntas iniciais podem ser definidas pelo professor no código. A partir das respostas do estudante, o modelo de linguagem analisa o raciocínio apresentado e formula autonomamente novas perguntas, de acordo com o contexto da interação e os conteúdos de referência.

Desta forma, a sequência de perguntas não depende de uma lista fixa previamente programada. O objetivo é permitir que o diálogo se adapte às respostas, às dificuldades identificadas e à evolução do raciocínio do estudante.

## 5. Organização dos módulos

A arquitetura modular permite separar as responsabilidades da aplicação, facilitando a manutenção, os testes e a evolução dos diferentes componentes.

A organização principal dos módulos é a seguinte:

| Módulo | Responsabilidade |
|---|---|
| `app.py` | Aplicação web e encaminhamento das interações |
| `tutorOhm.py` | Coordenação da interação pedagógica |
| `document_processing.py` | Processamento documental |
| `embeddings.py` | Geração de embeddings |
| `retrieval.py` | Recuperação de informação |
| `generation.py` | Geração de texto |
| `client.py` | Comunicação com os provedores LLM |
| `registro_interacoes.py` | Registo das interações |

## 6. Considerações sobre a arquitetura

A arquitetura do OhmTutor foi concebida para permitir a separação entre a interface de interação, a lógica pedagógica, os mecanismos de recuperação de informação e os serviços de geração de texto.

Esta organização permite evoluir os componentes de forma independente, mantendo a possibilidade de integrar diferentes provedores de modelos de linguagem e melhorar progressivamente as estratégias de acompanhamento pedagógico.

A modularidade também facilita a realização de testes automatizados e a identificação de problemas nos diferentes componentes do sistema.