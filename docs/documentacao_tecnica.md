# DOCUMENTAÇÃO TÉCNICA DO OHMTUTOR

## 1. Introdução

O OhmTutor é uma aplicação de tutoria virtual desenvolvida em Python, concebida para apoiar o processo de aprendizagem da Lei de Ohm através de interações orientadas por uma abordagem socrática.

O sistema utiliza modelos de linguagem (LLM) para analisar as respostas dos estudantes, identificar conhecimentos demonstrados, reconhecer possíveis dificuldades conceptuais e formular perguntas adaptativas que estimulem a reflexão e o raciocínio científico.

A aplicação integra mecanismos de recuperação de informação a partir de documentos de referência, permitindo fundamentar as interações nos conteúdos científicos disponibilizados ao tutor.

A presente documentação descreve as tecnologias utilizadas, a organização do projeto, os módulos de software, as suas principais funções e os mecanismos de integração que permitem o funcionamento do OhmTutor.

## 2. Tecnologias utilizadas

O desenvolvimento do OhmTutor utiliza tecnologias e bibliotecas destinadas à implementação da aplicação, ao processamento documental, à recuperação de informação e à integração com modelos de linguagem.

| Tecnologia ou biblioteca | Finalidade |
|---|---|
| Python | Linguagem principal de desenvolvimento. |
| Flask | Implementação da aplicação web e disponibilização dos endpoints de comunicação. |
| HTML5 | Estruturação da interface de utilizador. |
| CSS3 | Definição da apresentação visual e da responsividade da interface. |
| JavaScript | Gestão da interação com o estudante e comunicação assíncrona com o servidor. |
| SQLite | Armazenamento persistente das sessões e interações. |
| FAISS | Criação, armazenamento e pesquisa em índices vetoriais. |
| NumPy | Manipulação de vetores numéricos utilizados na recuperação de informação. |
| pypdf | Leitura e extração de texto de documentos PDF. |
| LangChain Text Splitters | Divisão dos documentos em segmentos de texto (*chunks*). |
| pytest | Implementação e execução de testes automatizados. |

A integração com modelos de linguagem e serviços de embeddings é realizada através de provedores externos ou locais, conforme a configuração definida para a aplicação.

## 3. Organização e estrutura do projeto

O projeto encontra-se organizado em diretórios que separam a lógica da aplicação, os materiais de referência, a interface, os testes e a documentação.

A estrutura principal é apresentada a seguir:

```text
Projeto_P0/
│
├── app.py
├── requirements.txt
├── .env
├── .env.example
├── README.md
├── Dockerfile
│
├── data/
│   ├── lei_de_ohm.pdf
│   ├── embeddings_lei_ohm.json
│   ├── indice_faiss.bin
│   └── ohmtutor.db
│
├── docs/
│   ├── apresentacao_P0.md
│   ├── arquitetura.md
│   ├── configuracao.md
│   ├── documentacao_tecnica.md
│   └── testes.md
│
├── notebooks/
│   └── teste_funcoes.ipynb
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
    ├── diagnostico_llm_interno.py
    ├── test_client.py
    ├── test_document_processing.py
    ├── test_embeddings.py
    ├── test_generation.py
    ├── test_registro_interacoes.py
    ├── test_retrieval.py
    └── test_tutorOhm.py
```

### 3.1. Diretório `src/`

Contém os módulos responsáveis pela lógica de funcionamento do OhmTutor, incluindo processamento documental, geração de embeddings, recuperação de informação, interação com modelos de linguagem, análise pedagógica e gestão de sessões.

### 3.2. Diretório `data/`

Armazena os materiais de referência e os recursos utilizados durante a execução da aplicação, nomeadamente o documento PDF, os embeddings, o índice FAISS e a base de dados SQLite.

### 3.3. Diretórios `templates/` e `static/`

O diretório `templates/` contém os ficheiros HTML utilizados pelo Flask. O diretório `static/` reúne os recursos de apresentação e interação, incluindo folhas de estilos CSS e código JavaScript.

### 3.4. Diretório `tests/`

Contém os testes automatizados destinados a verificar o comportamento dos diferentes módulos e componentes da aplicação.

### 3.5. Diretório `docs/`

Reúne os documentos de apresentação, arquitetura, configuração, documentação técnica e testes do projeto.

## 4. Módulo principal da aplicação: `app.py`

O ficheiro `app.py` constitui o ponto de entrada da aplicação e coordena a comunicação