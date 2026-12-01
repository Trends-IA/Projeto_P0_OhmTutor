# Configuração e Instalação do OhmTutor

## 1. Introdução

Este documento apresenta os procedimentos necessários para preparar o ambiente de desenvolvimento, instalar as dependências, configurar os provedores de modelos de linguagem (LLM) e executar a aplicação OhmTutor.
## 2. Requisitos do sistema

Para executar o OhmTutor em ambiente local, são necessários os seguintes recursos:

- **Sistema operativo:** Windows, Linux ou macOS.
- **Python:** versão 3.12 ou superior.
- **pip:** gestor de pacotes Python.
- **Ligação à Internet:** necessária para instalar dependências e comunicar com os provedores de modelos de linguagem.
- **Credenciais de acesso:** chave API válida do Google Gemini e/ou da OpenAI, conforme o provedor selecionado.
- **Espaço em disco:** suficiente para instalar as dependências e armazenar os documentos de referência, embeddings e índice FAISS.

O projeto utiliza Python, Flask, SQLite, FAISS e bibliotecas complementares para processamento documental, recuperação de informação e integração com modelos de linguagem.

## 3. Preparação do ambiente Python

Recomenda-se a utilização de um ambiente virtual para isolar as dependências do OhmTutor das restantes bibliotecas Python instaladas no sistema.

### 3.1. Criação do ambiente virtual

Na pasta principal do projeto, execute o seguinte comando no terminal:

```powershell
python -m venv .venv
```
Este comando cria a pasta `.venv`, onde serão instaladas as dependências específicas do projeto.

### 3.2. Ativação do ambiente virtual

No Windows, utilizando o PowerShell, execute:

```powershell
.\.venv\Scripts\Activate.ps1
```

Após a ativação, o prefixo `(.venv)` deverá aparecer no início da linha de comandos, indicando que o ambiente virtual está ativo.

Para confirmar a versão do Python utilizada, execute:

```powershell
python --version
```

No ambiente utilizado para o desenvolvimento do OhmTutor, a versão confirmada foi Python 3.12.12.
## 4. Instalação das dependências

Com o ambiente virtual ativado, instale as bibliotecas necessárias à execução do OhmTutor através do ficheiro `requirements.txt`:

```powershell
python -m pip install -r requirements.txt
```

Após a instalação, recomenda-se verificar a integridade das dependências:

```powershell
python -m pip check
```

O resultado esperado é:

```text
No broken requirements found.
```

Para confirmar que as principais bibliotecas podem ser importadas, execute:

```powershell
python -c "import flask, gunicorn, requests, dotenv, faiss, numpy, pypdf, langchain_text_splitters, openai, google.genai; print('Todas as bibliotecas foram importadas com sucesso!')"
```

Se a mensagem de confirmação for apresentada, a instalação das principais dependências foi concluída com sucesso.

## 5. Configuração dos serviços e variáveis de ambiente


### 5.1. Configuração geral

O OhmTutor utiliza variáveis de ambiente para armazenar as configurações dos provedores de modelos de linguagem, dos serviços de embeddings e da base de dados.

Na pasta principal do projeto, encontra-se o ficheiro `.env.example`, que apresenta um modelo das configurações necessárias.

Para preparar a configuração local, crie uma cópia desse ficheiro com o nome `.env`:

```powershell
Copy-Item .env.example .env
```

Em seguida, abra o ficheiro `.env` num editor de texto e preencha as configurações necessárias, incluindo as respetivas chaves API.

O ficheiro `.env` contém configurações locais e credenciais de acesso. Por razões de segurança, não deve ser partilhado nem incluído no repositório Git. O ficheiro `.env.example`, por sua vez, serve como modelo de configuração e não deve conter credenciais reais.

### 5.2. Configuração dos provedores LLM

O OhmTutor suporta três provedores de modelos de linguagem (LLM): Ollama, Google Gemini e OpenAI. A configuração é realizada através das variáveis de ambiente definidas no ficheiro `.env`.

**a) Ollama**

Para utilizar modelos executados localmente através do Ollama, configure:

```env
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=nome-do-modelo
```

O endereço deve corresponder ao serviço Ollama em execução, e o nome do modelo deve corresponder a um modelo disponível localmente.

**b) Google Gemini**

Para utilizar o serviço Google Gemini, configure:

```env
GEMINI_API_KEY=sua-chave-api
GEMINI_MODEL=gemini-3.5-flash
```

É necessário obter uma chave API válida para aceder ao serviço.

**c) OpenAI**

Para utilizar os modelos da OpenAI, configure:

```env
OPENAI_API_KEY=sua-chave-api
OPENAI_MODEL=gpt-4.1-mini
```

Também neste caso, é necessária uma chave API válida.

As chaves API devem ser mantidas em segurança e nunca devem ser publicadas ou partilhadas.

### 5.3. Configuração dos embeddings

O OhmTutor utiliza modelos de embeddings para transformar documentos de referência e perguntas dos estudantes em representações vetoriais, permitindo recuperar informação relevante durante o processo de tutoria.

A configuração dos embeddings é independente da configuração do modelo LLM utilizado para gerar texto. O sistema suporta três provedores:

**a) Google Gemini**

```env
GEMINI_API_KEY=sua-chave-api
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
```

**b) OpenAI**

```env
OPENAI_API_KEY=sua-chave-api
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
```

**c) Ollama**

```env
OLLAMA_HOST=http://localhost:11434
OLLAMA_EMBEDDING_MODEL=nome-do-modelo
```

A escolha do provedor e do respetivo modelo é realizada através das variáveis `EMBEDDING_MODE` e `EMBEDDING_PROVIDER`, apresentadas na secção seguinte.

Quando são utilizados os serviços Gemini ou OpenAI, é necessária uma chave API válida. No caso do Ollama, é necessário que o serviço esteja em execução e que o modelo de embeddings esteja disponível localmente.
### 5.4. Seleção automática e manual dos provedores

O OhmTutor permite selecionar os provedores de modelos de linguagem e de embeddings através dos modos `AUTO` e `MANUAL`.

**a) Seleção automática (AUTO)**

Neste modo, o sistema tenta utilizar os provedores pela ordem definida na respetiva variável de fallback. Caso ocorra uma falha num provedor, tenta utilizar o seguinte.

Para os modelos de linguagem, utiliza-se:

```env
LLM_MODE=AUTO
LLM_FALLBACK_ORDER=gemini,openai
```

Para os embeddings, utiliza-se:

```env
EMBEDDING_MODE=AUTO
EMBEDDING_FALLBACK_ORDER=ollama,gemini,openai
```

**b) Seleção manual (MANUAL)**

Neste modo, o sistema utiliza exclusivamente o provedor indicado, sem recorrer automaticamente aos restantes provedores.

Para os modelos de linguagem:

```env
LLM_MODE=MANUAL
LLM_PROVIDER=gemini
```

Para os embeddings:

```env
EMBEDDING_MODE=MANUAL
EMBEDDING_PROVIDER=gemini
```

**c) Configuração utilizada no desenvolvimento do OhmTutor**

Na configuração atual do projeto, os modelos de linguagem estão definidos em modo automático, com Gemini como primeira opção e OpenAI como alternativa. Os embeddings estão definidos em modo manual, utilizando exclusivamente o Gemini.

```env
LLM_MODE=AUTO
LLM_PROVIDER=gemini
LLM_FALLBACK_ORDER=gemini,openai

EMBEDDING_MODE=MANUAL
EMBEDDING_PROVIDER=gemini
```

**Nota:** quando o modo dos modelos de linguagem está definido como `AUTO`, a variável `LLM_PROVIDER` não determina a ordem de utilização dos provedores. Essa ordem é definida por `LLM_FALLBACK_ORDER`. De forma semelhante, `EMBEDDING_PROVIDER` é utilizado quando os embeddings estão em modo `MANUAL`.

## 6. Preparação dos materiais de referência

O OhmTutor utiliza documentos de referência para apoiar a recuperação de informação durante as interações com os estudantes. O processamento documental compreende a extração e preparação dos conteúdos, a geração de embeddings e a criação de um índice vetorial FAISS.

### 6.1. Organização dos materiais

Os materiais de referência encontram-se na pasta `data/` do projeto. Os principais ficheiros são:

- `lei_de_ohm.pdf`: documento PDF que contém os conteúdos de referência sobre a Lei de Ohm.
- `embeddings_lei_ohm.json`: ficheiro que armazena os segmentos de texto e os respetivos embeddings.
- `indice_faiss.bin`: ficheiro binário que contém o índice vetorial FAISS.

### 6.2. Processamento do documento PDF

O módulo `src/document_processing.py` implementa o processamento documental, compreendendo as seguintes operações:

1. Carregamento do documento PDF.
2. Extração do texto de todas as páginas.
3. Limpeza e normalização do texto extraído.
4. Divisão do conteúdo em segmentos (*chunks*).

Por predefinição, cada segmento pode conter até 1.000 caracteres, com uma sobreposição de 150 caracteres. A identificação da página de origem é preservada.

### 6.3. Geração e armazenamento dos embeddings

O módulo `src/embeddings.py` implementa a geração dos embeddings através do provedor configurado.

Os segmentos do documento são transformados em vetores numéricos, que são armazenados juntamente com os respetivos textos e informações de origem no ficheiro `embeddings_lei_ohm.json`.

O módulo também disponibiliza uma função para gerar embeddings das perguntas dos estudantes e outra para carregar e validar os dados armazenados.

### 6.4. Criação e armazenamento do índice FAISS

O módulo `src/retrieval.py` implementa a criação e gestão do índice vetorial FAISS.

A função `criar_indice()` utiliza os embeddings armazenados para construir o índice. A função `guardar_indice()` permite guardar o índice no ficheiro `indice_faiss.bin`, enquanto `carregar_indice()` permite recuperar um índice previamente criado.

### 6.5. Recuperação de informação

Durante a interação com o estudante, o sistema gera um embedding da pergunta e utiliza o índice FAISS para localizar os segmentos de texto mais relevantes do documento de referência.

Por predefinição, são considerados até três segmentos (*chunks*), aplicando-se um limiar mínimo de similaridade de 0,70.

A função `recuperar_contexto()`, implementada no módulo `src/retrieval.py`, realiza a pesquisa e organiza os resultados recuperados, incluindo as seguintes informações:

- Texto do segmento recuperado;
- Página de origem do documento;
- Valor de similaridade;
- Índice do segmento no conjunto de dados armazenado.

Os resultados são posteriormente utilizados para fornecer contexto relevante ao processo de análise das respostas e geração de feedback pedagógico pelo tutor.

## 7. Execução da aplicação

Após a instalação das dependências, configuração das variáveis de ambiente e preparação dos materiais de referência, a aplicação OhmTutor pode ser iniciada localmente.

### 7.1. Iniciar o servidor

Com o ambiente virtual ativado e a partir da pasta principal do projeto, execute:

```powershell
python app.py
```

O comando inicia o servidor Flask, que carrega os recursos necessários à aplicação, incluindo a base de dados, os embeddings e o índice vetorial FAISS.

### 7.2. Aceder à aplicação

Após o arranque bem-sucedido do servidor, abra um navegador e aceda ao seguinte endereço:

```text
http://127.0.0.1:8080
```

A página inicial do OhmTutor deverá ser apresentada no navegador.

### 7.3. Encerrar o servidor

Para interromper a execução da aplicação, volte ao terminal onde o servidor está em execução e pressione `Ctrl + C`.

**Nota:** a configuração atual utiliza `debug=True`, destinada ao desenvolvimento e à identificação de erros. Para disponibilizar a aplicação num ambiente de produção, deverão ser adotadas configurações apropriadas de segurança e execução. 

## 8. Verificação do funcionamento

Após a instalação, configuração e execução da aplicação, devem ser realizados testes para verificar o funcionamento dos principais componentes do OhmTutor.

### 8.1. Verificação do arranque da aplicação

A execução do comando `python app.py` deve iniciar o servidor Flask sem erros impeditivos. No terminal, deverá ser apresentada a indicação do endereço local de acesso:

`http://127.0.0.1:8080`

A página inicial deve ser apresentada corretamente no navegador, confirmando a disponibilidade da interface da aplicação.

### 8.2. Verificação dos recursos de recuperação de informação

Durante o arranque, a aplicação carrega os recursos necessários à recuperação de informação, incluindo os embeddings e o índice vetorial FAISS.

Durante uma interação, o sistema deve gerar o embedding da pergunta do estudante e utilizá-lo para recuperar segmentos relevantes do material didático.

O funcionamento deste componente pode ser acompanhado pelos registos apresentados no terminal.

### 8.3. Verificação da comunicação com os modelos de linguagem

O OhmTutor utiliza os provedores de modelos de linguagem configurados para realizar a análise das respostas e gerar feedback pedagógico.

Durante os testes, devem ser verificadas a comunicação com o provedor principal e, quando necessário, a utilização automática do provedor alternativo (*fallback*).

A comunicação bem-sucedida é indicada pelos registos de resposta obtida e pelo processamento normal das mensagens.

### 8.4. Verificação da interação pedagógica

Para verificar o funcionamento do tutor, deve ser realizada uma sessão de diálogo sobre a Lei de Ohm.

Durante a interação, recomenda-se testar respostas corretas, parcialmente corretas e incorretas, observando se o tutor:

- Analisa a resposta considerando a questão apresentada e o material didático;
- Reconhece os conhecimentos demonstrados pelo estudante;
- Identifica erros e lacunas quando existem evidências;
- Formula perguntas orientadoras adaptadas às respostas;
- Mantém a continuidade do diálogo e o contexto da interação;
- Evita apresentar diretamente a solução, privilegiando a reflexão do estudante.

A verificação deve considerar não apenas a apresentação das mensagens, mas também a coerência científica e a adequação pedagógica das perguntas e do feedback produzido.

## 9. Resolução de problemas comuns

Durante a instalação, configuração e utilização do OhmTutor, podem ocorrer problemas relacionados com o ambiente Python, as variáveis de ambiente, os serviços dos modelos de linguagem e os recursos de recuperação de informação. Esta secção apresenta alguns problemas comuns e os procedimentos recomendados para a sua resolução.

### 9.1. O comando `python app.py` não inicia a aplicação

**Possíveis causas:**
- O ambiente virtual não está ativado;
- As dependências do projeto não foram instaladas;
- O comando está a ser executado fora da pasta principal do projeto.

**Procedimentos de resolução:**
1. Confirmar se o terminal está aberto na pasta principal do projeto;
2. Ativar o ambiente virtual;
3. Instalar as dependências, caso necessário;
4. Executar novamente `python app.py`;
5. Consultar a mensagem de erro apresentada no terminal.

### 9.2. Erro na configuração das variáveis de ambiente

**Possíveis causas:**
- O ficheiro `.env` não existe ou não está na localização esperada;
- Uma ou mais variáveis de ambiente estão incorretas;
- A chave de API do provedor não foi definida ou é inválida.

**Procedimentos de resolução:**
1. Confirmar a existência do ficheiro `.env` na pasta principal do projeto;
2. Verificar se as variáveis necessárias estão definidas corretamente;
3. Confirmar se a chave de API corresponde ao provedor configurado;
4. Reiniciar a aplicação após qualquer alteração.

**Nota:** as chaves de API são credenciais privadas e não devem ser partilhadas ou incluídas em repositórios públicos.

### 9.3. Falha na comunicação com o modelo de linguagem

**Possíveis causas:**
- Indisponibilidade temporária do serviço do provedor;
- Limites de utilização da API atingidos;
- Problemas de ligação à Internet;
- Chave de API inválida ou configuração incorreta.

**Procedimentos de resolução:**
1. Verificar a ligação à Internet;
2. Consultar os registos apresentados no terminal;
3. Confirmar a validade da chave de API e a configuração do provedor;
4. Aguardar alguns instantes e repetir a operação;
5. Verificar se o provedor alternativo (*fallback*) está corretamente configurado.

Quando o provedor principal está temporariamente indisponível, o sistema poderá recorrer automaticamente ao provedor alternativo, de acordo com a configuração definida.

### 9.4. Erros no carregamento dos embeddings ou do índice FAISS

**Possíveis causas:**
- Ausência dos ficheiros necessários na pasta `data/`;
- Ficheiros de embeddings ou índice FAISS inválidos;
- Incompatibilidade entre os embeddings armazenados e o modelo utilizado para gerar novos vetores.

**Procedimentos de resolução:**
1. Confirmar a existência dos ficheiros `embeddings_lei_ohm.json` e `indice_faiss.bin`;
2. Verificar se os ficheiros correspondem aos materiais de referência utilizados;
3. Caso os ficheiros estejam ausentes ou inválidos, repetir o processamento documental e a criação do índice;
4. Reiniciar a aplicação.

### 9.5. A aplicação apresenta um erro durante a interação com o estudante

**Possíveis causas:**
- Falha na resposta do modelo de linguagem;
- Resposta do modelo num formato diferente do esperado;
- Erro durante a análise da resposta ou a geração do feedback.

**Procedimentos de resolução:**
1. Consultar o terminal para identificar a mensagem de erro;
2. Verificar se a comunicação com o provedor de modelos de linguagem foi bem-sucedida;
3. Confirmar se a resposta produzida pelo modelo respeita a estrutura de dados esperada;
4. Repetir a interação após a resolução do problema.

### 9.6. A aplicação não está acessível no navegador

**Possíveis causas:**
- O servidor Flask não está em execução;
- A aplicação foi iniciada numa porta diferente;
- A porta configurada já está a ser utilizada por outro processo.

**Procedimentos de resolução:**
1. Confirmar se o servidor está em execução no terminal;
2. Verificar o endereço e a porta apresentados durante o arranque;
3. Confirmar se o navegador está a utilizar o endereço correto: `http://127.0.0.1:8080`;
4. Se necessário, identificar e resolver conflitos com outros processos que utilizem a mesma porta.

**Nota final:** quando um problema persistir, recomenda-se guardar a mensagem de erro apresentada no terminal e identificar a operação que estava a ser executada. Estas informações facilitam o diagnóstico e a correção da falha.