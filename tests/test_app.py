
import app as modulo_app


def test_pagina_inicial():
    """Verifica se a página inicial é carregada correctamente."""

    cliente = modulo_app.app.test_client()

    resposta = cliente.get("/")

    assert resposta.status_code == 200
    assert b"html" in resposta.data.lower()


def test_iniciar_sessao():
    """Verifica se o endpoint inicia correctamente uma sessão."""

    cliente = modulo_app.app.test_client()

    resposta = cliente.get("/api/iniciar")

    assert resposta.status_code == 200

    dados = resposta.get_json()

    assert dados is not None
    assert "mensagens" in dados
    assert len(dados["mensagens"]) == 2
    assert dados["input_enabled"] is True



def test_identificacao_estudante(monkeypatch):
    """Verifica se o tutor identifica o estudante correctamente."""

    # Simular a função de identificação, sem chamar serviços externos
    monkeypatch.setattr(
        modulo_app,
        "iniciar_sessao",
        lambda nome, apelido: f"Olá, {nome} {apelido}!"
    )

    cliente = modulo_app.app.test_client()

    # Iniciar a conversa
    cliente.get("/api/iniciar")

    # Enviar nome e apelido
    resposta = cliente.post(
        "/api/mensagem",
        json={"mensagem": "João António"}
    )

    assert resposta.status_code == 200

    dados = resposta.get_json()

    assert len(dados["mensagens"]) == 2
    assert dados["mensagens"][0]["texto"] == "Olá, João António!"
    assert "Queres começar" in dados["mensagens"][1]["texto"]
    assert dados["input_enabled"] is True

    # Confirmar os dados guardados na sessão Flask
    with cliente.session_transaction() as sessao:
        assert sessao["nome"] == "João"
        assert sessao["apelido"] == "António"
        assert sessao["etapa"] == "confirmacao"

def test_confirmacao_inicio_aprendizagem(monkeypatch):
    """Verifica se o tutor inicia a aprendizagem após confirmação."""

    # Simular a decisão do estudante
    monkeypatch.setattr(
        modulo_app,
        "verificar_continuacao",
        lambda texto: "continuar"
    )

    # Simular a recuperação do contexto didáctico
    monkeypatch.setattr(
        modulo_app,
        "recuperar_contexto",
        lambda *args, **kwargs: "Contexto sobre a Lei de Ohm."
    )

    # Simular a geração da primeira pergunta
    monkeypatch.setattr(
        modulo_app,
        "gerar_pergunta",
        lambda contexto: "O que acontece à corrente quando aumentamos a tensão?"
    )

    # Simular o registo da sessão na base de dados
    monkeypatch.setattr(
        modulo_app,
        "registar_sessao",
        lambda nome: "sessao_teste_001"
    )

    cliente = modulo_app.app.test_client()

    # Iniciar a conversa
    cliente.get("/api/iniciar")

    # Identificar o estudante
    cliente.post(
        "/api/mensagem",
        json={"mensagem": "João António"}
    )

    # Confirmar o início da aprendizagem
    resposta = cliente.post(
        "/api/mensagem",
        json={"mensagem": "Sim"}
    )

    assert resposta.status_code == 200

    dados = resposta.get_json()

    assert len(dados["mensagens"]) == 2
    assert "Excelente" in dados["mensagens"][0]["texto"]
    assert dados["mensagens"][1]["texto"] == (
        "O que acontece à corrente quando aumentamos a tensão?"
    )
    assert dados["input_enabled"] is True

    # Confirmar a transição para a etapa de resposta
    with cliente.session_transaction() as sessao:
        assert sessao["etapa"] == "resposta"
        assert sessao["id_sessao"] == "sessao_teste_001"

    # Confirmar que a sessão foi guardada na memória
    assert "sessao_teste_001" in modulo_app.sessoes_ativas



def test_processar_resposta_estudante(monkeypatch):
    """Verifica se a resposta do estudante é analisada e registada."""

    # Limpar sessões anteriores para evitar interferências
    modulo_app.sessoes_ativas.clear()

    analise_teste = {
        "conceitos_corretos": ["A corrente depende da tensão"],
        "erros_identificados": [],
        "lacunas": [],
        "possiveis_concecoes_alternativas": [],
        "conhecimentos_complementares": [],
        "nivel_compreensao": "adequado"
    }

    # Simular as funções de IA
    monkeypatch.setattr(
        modulo_app,
        "analisar_resposta",
        lambda pergunta, resposta, contexto: analise_teste
    )

    monkeypatch.setattr(
        modulo_app,
        "gerar_feedback",
        lambda analise: "Muito bem! Como explicarias essa relação?"
    )

    # Simular o registo da interacção
    interacoes_registadas = []

    monkeypatch.setattr(
        modulo_app,
        "registar_interacao",
        lambda *args: interacoes_registadas.append(args)
    )

    # Simular o registo da sessão com identificador único
    monkeypatch.setattr(
        modulo_app,
        "registar_sessao",
        lambda nome: "sessao_teste_resposta"
    )

    cliente = modulo_app.app.test_client()

    # Preparar a sessão
    cliente.get("/api/iniciar")

    cliente.post(
        "/api/mensagem",
        json={"mensagem": "João António"}
    )

    cliente.post(
        "/api/mensagem",
        json={"mensagem": "Sim"}
    )

    # Enviar resposta à pergunta do tutor
    resposta = cliente.post(
        "/api/mensagem",
        json={
            "mensagem": "A corrente aumenta quando a tensão aumenta."
        }
    )

    assert resposta.status_code == 200

    dados = resposta.get_json()

    assert len(dados["mensagens"]) == 2
    assert dados["mensagens"][0]["texto"] == (
        "Muito bem! Como explicarias essa relação?"
    )
    assert dados["input_enabled"] is True

    # Verificar se a interacção foi registada
    assert len(interacoes_registadas) == 1

    # Verificar a transição de etapa
    with cliente.session_transaction() as sessao:
        assert sessao["etapa"] == "continuacao"
        id_sessao = sessao["id_sessao"]

    # Verificar o histórico da sessão
    assert id_sessao == "sessao_teste_resposta"

    sessao_ativa = modulo_app.sessoes_ativas[id_sessao]

    assert len(sessao_ativa["historico"]) == 1

    assert sessao_ativa["historico"][0]["resposta"] == (
        "A corrente aumenta quando a tensão aumenta."
    )

def test_continuar_aprendizagem(monkeypatch):
    """Verifica se o tutor gera uma nova pergunta ao continuar."""

    modulo_app.sessoes_ativas.clear()

    # Simular as decisões do estudante
    monkeypatch.setattr(
        modulo_app,
        "verificar_continuacao",
        lambda texto: "continuar"
    )

    # Simular recuperação do contexto
    monkeypatch.setattr(
        modulo_app,
        "recuperar_contexto",
        lambda *args, **kwargs: "Contexto sobre a Lei de Ohm."
    )

    # Simular geração das perguntas
    perguntas_geradas = []

    def gerar_pergunta_simulada(contexto, historico=None):
        perguntas_geradas.append((contexto, historico))

        if historico is None:
            return "O que é a Lei de Ohm?"

        return "Como se relacionam a tensão, a corrente e a resistência?"

    monkeypatch.setattr(
        modulo_app,
        "gerar_pergunta",
        gerar_pergunta_simulada
    )

    # Simular registo da sessão
    monkeypatch.setattr(
        modulo_app,
        "registar_sessao",
        lambda nome: "sessao_teste_continuacao"
    )

    # Simular análise e feedback
    monkeypatch.setattr(
        modulo_app,
        "analisar_resposta",
        lambda *args: {"nivel_compreensao": "adequado"}
    )

    monkeypatch.setattr(
        modulo_app,
        "gerar_feedback",
        lambda analise: "Muito bem! Vamos aprofundar o assunto."
    )

    monkeypatch.setattr(
        modulo_app,
        "registar_interacao",
        lambda *args: None
    )

    cliente = modulo_app.app.test_client()

    # Iniciar conversa e identificar estudante
    cliente.get("/api/iniciar")

    cliente.post(
        "/api/mensagem",
        json={"mensagem": "João António"}
    )

    # Confirmar início da aprendizagem
    cliente.post(
        "/api/mensagem",
        json={"mensagem": "Sim"}
    )

    # Responder à primeira pergunta
    cliente.post(
        "/api/mensagem",
        json={"mensagem": "A corrente depende da tensão e da resistência."}
    )

    # Solicitar continuação da aprendizagem
    resposta = cliente.post(
        "/api/mensagem",
        json={"mensagem": "Sim"}
    )

    assert resposta.status_code == 200

    dados = resposta.get_json()

    assert len(dados["mensagens"]) == 2
    assert dados["mensagens"][0]["texto"] == (
        "Vamos continuar a aprender!"
    )

    assert dados["mensagens"][1]["texto"] == (
        "Como se relacionam a tensão, a corrente e a resistência?"
    )

    assert dados["input_enabled"] is True

    # Confirmar que a nova pergunta recebeu o histórico
    assert len(perguntas_geradas) == 2
    assert perguntas_geradas[1][1] is not None
    assert len(perguntas_geradas[1][1]) == 1

    # Confirmar actualização da sessão
    with cliente.session_transaction() as sessao:
        assert sessao["etapa"] == "resposta"

    id_sessao = "sessao_teste_continuacao"

    assert modulo_app.sessoes_ativas[id_sessao]["pergunta"] == (
        "Como se relacionam a tensão, a corrente e a resistência?"
    )


def test_encerrar_sessao(monkeypatch):
    """Verifica se a sessão é encerrada correctamente."""

    modulo_app.sessoes_ativas.clear()

    # Simular a verificação de continuação
    chamadas = {"contador": 0}

    def simular_verificacao_continuacao(texto):
        chamadas["contador"] += 1

        if chamadas["contador"] == 1:
            return "continuar"

        return "encerrar"

    monkeypatch.setattr(
        modulo_app,
        "verificar_continuacao",
        simular_verificacao_continuacao
    )

    # Simular recuperação do contexto
    monkeypatch.setattr(
        modulo_app,
        "recuperar_contexto",
        lambda *args, **kwargs: "Contexto sobre a Lei de Ohm."
    )

    # Simular geração de perguntas
    monkeypatch.setattr(
        modulo_app,
        "gerar_pergunta",
        lambda *args, **kwargs: "O que é a Lei de Ohm?"
    )

    # Simular análise da resposta do estudante
    monkeypatch.setattr(
        modulo_app,
        "analisar_resposta",
        lambda *args, **kwargs: {
            "conceitos_corretos": [],
            "erros_identificados": [],
            "lacunas": [],
            "possiveis_concecoes_alternativas": [],
            "conhecimentos_complementares": [],
            "nivel_compreensao": "inicial"
        }
    )

    # Simular geração de feedback
    monkeypatch.setattr(
        modulo_app,
        "gerar_feedback",
        lambda analise: "Vamos aprofundar o teu raciocínio."
    )

    # Simular registo da sessão e da interacção
    monkeypatch.setattr(
        modulo_app,
        "registar_sessao",
        lambda nome: "sessao_teste_encerramento"
    )

    monkeypatch.setattr(
        modulo_app,
        "registar_interacao",
        lambda *args, **kwargs: None
    )

    # Registar chamadas de encerramento
    sessoes_encerradas = []

    monkeypatch.setattr(
        modulo_app,
        "encerrar_sessao_db",
        lambda id_sessao: sessoes_encerradas.append(id_sessao)
    )

    cliente = modulo_app.app.test_client()

    # 1. Iniciar conversa
    cliente.get("/api/iniciar")

    # 2. Identificar estudante
    cliente.post(
        "/api/mensagem",
        json={"mensagem": "João António"}
    )

    # 3. Confirmar início da aprendizagem
    cliente.post(
        "/api/mensagem",
        json={"mensagem": "Sim"}
    )

    id_sessao = "sessao_teste_encerramento"

    # Confirmar que a sessão foi criada
    assert id_sessao in modulo_app.sessoes_ativas

    # 4. Responder à primeira pergunta
    resposta_estudante = cliente.post(
        "/api/mensagem",
        json={
            "mensagem": "A corrente depende da tensão e da resistência."
        }
    )

    assert resposta_estudante.status_code == 200

    # 5. Solicitar encerramento da sessão
    resposta = cliente.post(
        "/api/mensagem",
        json={"mensagem": "Não"}
    )

    assert resposta.status_code == 200

    dados = resposta.get_json()

    # Verificar resposta apresentada ao estudante
    assert dados["input_enabled"] is False
    assert dados["restart"] is True
    assert "Sessão terminada!" in dados["mensagens"][0]["texto"]

    # Verificar registo do encerramento na base de dados
    assert sessoes_encerradas == [id_sessao]

    # Verificar remoção da sessão da memória
    assert id_sessao not in modulo_app.sessoes_ativas

    # Verificar limpeza da sessão Flask
    with cliente.session_transaction() as sessao:
        assert sessao.get("id_sessao") is None
        assert sessao["etapa"] == "encerrada"



def test_mensagem_vazia():
    """Verifica se a aplicação rejeita mensagens vazias."""

    cliente = modulo_app.app.test_client()

    cliente.get("/api/iniciar")

    resposta = cliente.post(
        "/api/mensagem",
        json={"mensagem": ""}
    )

    assert resposta.status_code == 400



def test_identificacao_incompleta():
    """Verifica se o tutor solicita nome e apelido."""

    cliente = modulo_app.app.test_client()

    cliente.get("/api/iniciar")

    resposta = cliente.post(
        "/api/mensagem",
        json={"mensagem": "João"}
    )

    assert resposta.status_code == 200

    dados = resposta.get_json()

    assert "mensagens" in dados
    assert modulo_app.sessoes_ativas == {}

    with cliente.session_transaction() as sessao:
        assert sessao["etapa"] == "identificacao"



def test_identificacao_com_erro(monkeypatch):
    """Verifica o tratamento de erros durante a identificação."""

    def simular_erro_identificacao(nome, apelido):
        raise ValueError("Não foi possível validar a identificação.")

    monkeypatch.setattr(
        modulo_app,
        "iniciar_sessao",
        simular_erro_identificacao
    )

    cliente = modulo_app.app.test_client()

    cliente.get("/api/iniciar")

    resposta = cliente.post(
        "/api/mensagem",
        json={"mensagem": "João António"}
    )

    assert resposta.status_code == 200

    dados = resposta.get_json()

    assert "mensagens" in dados
    assert any(
        "Não foi possível validar a identificação."
        in mensagem["texto"]
        for mensagem in dados["mensagens"]
    )

    with cliente.session_transaction() as sessao:
        assert sessao["etapa"] == "identificacao"



def test_llm_indisponivel(monkeypatch):
    """Verifica o tratamento de indisponibilidade dos provedores LLM."""

    # Simular a decisão do estudante
    monkeypatch.setattr(
        modulo_app,
        "verificar_continuacao",
        lambda texto: "continuar"
    )

    # Simular a recuperação do contexto didáctico
    monkeypatch.setattr(
        modulo_app,
        "recuperar_contexto",
        lambda *args, **kwargs: "Contexto sobre a Lei de Ohm."
    )

    # Simular a indisponibilidade dos provedores LLM
    def simular_indisponibilidade(contexto):
        raise modulo_app.LLMUnavailableError(
            "Gemini 503; OpenAI timeout"
        )

    monkeypatch.setattr(
        modulo_app,
        "gerar_pergunta",
        simular_indisponibilidade
    )

    cliente = modulo_app.app.test_client()

    # Iniciar a conversa
    cliente.get("/api/iniciar")

    # Identificar o estudante
    cliente.post(
        "/api/mensagem",
        json={"mensagem": "João António"}
    )

    # Confirmar o início da aprendizagem
    resposta = cliente.post(
        "/api/mensagem",
        json={"mensagem": "Sim"}
    )

    # Verificar o código HTTP
    assert resposta.status_code == 503

    dados = resposta.get_json()

    # Verificar se existe uma mensagem de erro compreensível
    assert "erro" in dados
    assert "temporariamente indisponível" in dados["erro"]

    # Verificar se os detalhes técnicos não são apresentados
    assert "Gemini 503" not in dados["erro"]
    assert "OpenAI timeout" not in dados["erro"]

    # Verificar se o estudante pode tentar novamente
    assert dados["input_enabled"] is True

    # Verificar se a sessão continua na etapa de confirmação
    with cliente.session_transaction() as sessao:
        assert sessao["etapa"] == "confirmacao"



