
*APRESENTAÇÃO DO PROJETO P0*
*Tema:* Tutor inteligente para aprendizagem da lei de Ohm

*Problema:* Na qualidade de professor de Física, tenho observado frequentemente situações em que o professor disponibiliza materiais de apoio para que os estudantes realizem leituras e aprofundem os conteúdos abordados nas aulas. No entanto, devido ao elevado número de estudantes por turma, o professor nem sempre dispõe de condições para acompanhar individualmente a evolução da aprendizagem de cada estudante, identificar as suas dificuldades conceptuais e oferecer feedback personalizado durante o processo de estudo. Esta situação pode dificultar a identificação atempada de dúvidas e conceções equivocadas, sobretudo em conteúdos que exigem compreensão das relações entre grandezas físicas e aplicação do conhecimento na resolução de problemas, como acontece no estudo da Lei de Ohm.

*Descrição da solução proposta:* 
O OhmTutor é um tutor inteligente concebido para apoiar a aprendizagem da Lei de Ohm por meio de uma interação pedagógica baseada no método socrático. Diferentemente de um chatbot convencional, no qual o estudante geralmente inicia a interação apresentando perguntas ou dúvidas, no OhmTutor é o próprio agente que assume a iniciativa de conduzir o processo de aprendizagem. Com base nos materiais de estudo disponibilizados pelo professor, o agente apresenta questões ao estudante, analisa as respostas recebidas e formula novas perguntas de forma adaptativa. Assim, procura estimular o raciocínio, promover a reflexão sobre os conceitos físicos e identificar possíveis dificuldades de compreensão, orientando progressivamente o estudante na construção do conhecimento.

# ORGANIZAÇÃO TÉCNICA DO PROJETO P0

## 1. Estrutura do projeto

O OhmTutor está organizado numa estrutura modular, com separação entre os componentes responsáveis pela interface do utilizador, comunicação com modelos de linguagem, processamento de documentos, recuperação de informação, geração de respostas, registo das interações e testes.
A estrutura atual do projeto é apresentada a seguir:

```text
Projeto_P0/
│
├── .env
├── .gitignore
├── app.py
│
├── data/
│   ├── embeddings_lei_ohm.json
│   ├── indice_faiss.bin
│   ├── lei_de_ohm.pdf
│   ├── ohmtutor.db
│   └── teste_escrita.txt
│
├── docs/
│   └── apresentacao_P0.md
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
    └── test_generation.py
```

*Nota: foram omitidos da representação os diretórios e ficheiros temporários, como `__pycache__`, `.pytest_cache`, ficheiros `.pyc` e checkpoints do Jupyter.*

## 2. Organização dos componentes

A organização do projeto contempla os seguintes componentes:

| Componente | Responsabilidade |
|---|---|
| `app.py` | Ponto de entrada da aplicação. |
| `src/client.py` | Módulo destinado à comunicação com o serviço de modelos de linguagem. |
| `src/document_processing.py` | Módulo de processamento dos documentos de apoio. |
| `src/embeddings.py` | Módulo relacionado com a geração de representações vetoriais dos documentos. |
| `src/retrieval.py` | Módulo destinado à recuperação de informação relevante. |
| `src/generation.py` | Módulo responsável pela geração de respostas. |
| `src/tutorOhm.py` | Módulo que contém a lógica do tutor inteligente. |
| `src/registro_interacoes.py` | Módulo destinado ao registo das interações. |
| `templates/` | Contém os modelos HTML da interface. |
| `static/` | Contém os ficheiros CSS e JavaScript utilizados na interface. |
| `data/` | Armazena documentos, embeddings, índice vetorial e base de dados. |
| `notebooks/` | Espaço destinado a experiências e testes exploratórios. |
| `tests/` | Contém os testes automatizados do projeto. |
| `docs/` | Armazena a documentação técnica e descritiva. |

## 3. Ambiente de desenvolvimento

O desenvolvimento e a execução atual do OhmTutor são realizados em ambiente Windows, utilizando Python através da distribuição Anaconda.

As informações verificadas no ambiente são:

- **Sistema operativo:** Windows.
- **Versão do Python:** 3.12.12.
- **Distribuição:** Anaconda.
- **Localização do interpretador:** `C:\Anaconda3\python.exe`.
- **Gestor de pacotes:** pip 25.2.

O ambiente contém bibliotecas relevantes para o desenvolvimento de aplicações de inteligência artificial, processamento de documentos, integração com modelos de linguagem, recuperação vetorial e desenvolvimento web.

Entre as bibliotecas identificadas encontram-se Flask, OpenAI, google-genai, Ollama, FAISS CPU, LangChain Core e PyPDF.

A lista definitiva das dependências utilizadas pelo projeto será estabelecida após a análise dos módulos Python e a verificação das importações efetivamente realizadas.

## 4. Organização e proteção dos ficheiros

O projeto possui um ficheiro `.gitignore`, inicialmente configurado para excluir:

- `.env`;
- diretórios `__pycache__/`;
- ficheiros `*.pyc`.

Estas regras permitem evitar a inclusão de credenciais e ficheiros temporários ou compilados no controlo de versões.

A configuração será posteriormente complementada para contemplar outros ficheiros temporários, caches de testes e ambientes virtuais.

Os ficheiros armazenados em `data/` serão avaliados individualmente para determinar quais são necessários à reprodução da aplicação e, consequentemente, devem ser incluídos no controlo de versões.


# Estado atual do projeto

Atualmente, a aplicação OhmTutor encontra-se funcional no ambiente local do computador, sendo executada através do ficheiro app.py.

O ciclo normal de interação entre o estudante e o tutor funciona, permitindo a realização da sequência de comunicação prevista na aplicação. Assim, o projeto já dispõe de uma versão funcional que serve de base para o desenvolvimento e aperfeiçoamento das funcionalidades pedagógicas.

Apesar do funcionamento atual, foram identificadas algumas oportunidades de melhoria, nomeadamente:

Aperfeiçoamento dos prompts de feedback: melhorar as instruções fornecidas ao modelo de linguagem para produzir feedback pedagógico mais adequado às respostas dos estudantes.

Qualidade das respostas: melhorar a clareza, a precisão científica e a relevância pedagógica das respostas produzidas pelo tutor.

Qualidade da interação pedagógica: aperfeiçoar a capacidade do tutor de orientar o raciocínio dos estudantes e conduzir a aprendizagem por meio de perguntas adaptativas.

Estas melhorias serão desenvolvidas progressivamente, procurando preservar o ciclo normal de funcionamento já implementado.


