# Testes, resultados e correções

## 1. Objectivo dos testes

Os testes do OhmTutor têm como objectivo verificar o funcionamento dos diferentes módulos da aplicação, assegurar a integração entre os componentes e avaliar o comportamento do sistema perante entradas inválidas, falhas de configuração e indisponibilidade dos serviços de modelos de linguagem (LLM).

## 2. Execução dos testes

Os testes automatizados foram desenvolvidos com a biblioteca `pytest`.

Para executar todos os testes, utilizar o comando:

```powershell
python -m pytest -v
```

Para executar os testes de um módulo específico:

```powershell
python -m pytest tests/test_client.py -v
```

## 3. Resultados obtidos

Na última execução da suite completa foram recolhidos 129 testes.

**Resultado: 129 testes aprovados, sem falhas.**

Os testes abrangem os seguintes componentes:

- Aplicação Flask e gestão das sessões;
- Configuração e comunicação com os provedores LLM;
- Processamento de documentos PDF;
- Geração e armazenamento de embeddings;
- Geração de perguntas, análise das respostas e feedback;
- Registo e consulta das interações;
- Recuperação de contexto;
- Funcionalidades e lógica do tutor.

## 4. Testes de tratamento de erros do LLM

Foram acrescentados testes específicos para verificar o comportamento do cliente LLM perante diferentes situações:

- Ausência da credencial do Gemini;
- Credencial inválida do Gemini;
- Timeout na comunicação com o Gemini;
- Falha de comunicação;
- Resposta vazia do serviço;
- Indisponibilidade dos provedores de texto.

Estes testes verificam se as falhas são tratadas de forma controlada, permitindo à aplicação apresentar mensagens adequadas sem expor detalhes técnicos ao estudante.

## 5. Testes simulados e serviços reais

Parte dos testes utiliza simulações (`monkeypatch`) para reproduzir situações de erro, como credenciais inválidas, timeouts e falhas de comunicação.

As simulações permitem verificar o comportamento da aplicação sem depender da disponibilidade dos serviços externos nem utilizar credenciais reais.

Os testes automatizados não representam, por si só, uma validação integral da comunicação real com todos os provedores LLM. Essa validação deve ser realizada separadamente, com as respectivas configurações e credenciais válidas.

## 6. Correções realizadas

Durante o desenvolvimento e a validação foram identificados e corrigidos problemas relacionados com:

- Organização dos testes por módulo e responsabilidade;
- Tratamento de erros na comunicação com os provedores LLM;
- Validação de configurações e credenciais;
- Tratamento de respostas vazias;
- Tratamento de indisponibilidade dos serviços;
- Separação dos testes do cliente LLM dos testes da aplicação Flask.

## 7. Conclusão

A suite de testes apresenta 129 testes aprovados, sem falhas na última execução.

Os resultados demonstram que os principais componentes do OhmTutor apresentam o comportamento esperado nos cenários automatizados testados.

A aprovação dos testes constitui uma evidência de validação funcional e técnica do projecto, sem substituir a necessidade de testes de utilização e validação com serviços externos em ambiente real.

