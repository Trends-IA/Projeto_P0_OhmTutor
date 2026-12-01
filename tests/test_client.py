
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

# Permitir importar os módulos da pasta src
BASE_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = BASE_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import client


# ==================================================
# TESTES DAS CONFIGURAÇÕES DOS PROVEDORES
# ==================================================

def test_configuracao_ollama_valida(monkeypatch):
    monkeypatch.setenv("OLLAMA_HOST", "http://localhost:11434")
    monkeypatch.setenv("OLLAMA_MODEL", "qwen3.5:9b")

    config = client.carregar_configuracoes("ollama")

    assert config["provedor"] == "ollama"
    assert config["host"] == "http://localhost:11434"
    assert config["modelo"] == "qwen3.5:9b"


def test_configuracao_gemini_valida(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "chave-teste")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-modelo-teste")

    config = client.carregar_configuracoes("gemini")

    assert config["provedor"] == "gemini"
    assert config["api_key"] == "chave-teste"
    assert config["modelo"] == "gemini-modelo-teste"


def test_configuracao_openai_valida(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "chave-teste")
    monkeypatch.setenv("OPENAI_MODEL", "modelo-teste")

    config = client.carregar_configuracoes("openai")

    assert config["provedor"] == "openai"
    assert config["api_key"] == "chave-teste"
    assert config["modelo"] == "modelo-teste"


def test_configuracao_sem_api_key_gemini(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("GEMINI_MODEL", "modelo-teste")

    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        client.carregar_configuracoes("gemini")


def test_provedor_nao_suportado():
    with pytest.raises(ValueError, match="Provedor não suportado"):
        client.carregar_configuracoes("provedor_inexistente")


# ==================================================
# TESTES DA GERAÇÃO DE TEXTO
# ==================================================

def test_prompt_vazio():
    with pytest.raises(ValueError, match="prompt"):
        client.enviar_prompt_llm("")


def test_prompt_apenas_com_espacos():
    with pytest.raises(ValueError, match="prompt"):
        client.enviar_prompt_llm("   ")


def test_modo_manual_utiliza_apenas_provedor_selecionado(monkeypatch):
    monkeypatch.setenv("LLM_MODE", "MANUAL")
    monkeypatch.setenv("LLM_PROVIDER", "gemini")

    with patch.object(
        client,
        "carregar_configuracoes",
        return_value={"modelo": "modelo-teste"}
    ), patch.object(
        client,
        "enviar_prompt_gemini",
        return_value="Resposta Gemini"
    ) as gemini, patch.object(
        client,
        "enviar_prompt_ollama"
    ) as ollama, patch.object(
        client,
        "enviar_prompt_openai"
    ) as openai:

        resposta = client.enviar_prompt_llm("Explica a Lei de Ohm.")

    assert resposta == "Resposta Gemini"
    gemini.assert_called_once()
    ollama.assert_not_called()
    openai.assert_not_called()


def test_modo_auto_utiliza_gemini_sem_ollama(monkeypatch):
    monkeypatch.setenv("LLM_MODE", "AUTO")
    monkeypatch.setenv("LLM_FALLBACK_ORDER", "gemini,openai")

    with patch.object(
        client,
        "carregar_configuracoes",
        return_value={"modelo": "modelo-teste"}
    ), patch.object(
        client,
        "enviar_prompt_gemini",
        return_value="Resposta Gemini"
    ) as gemini, patch.object(
        client,
        "enviar_prompt_openai"
    ) as openai, patch.object(
        client,
        "enviar_prompt_ollama"
    ) as ollama:

        resposta = client.enviar_prompt_llm("Explica a Lei de Ohm.")

    assert resposta == "Resposta Gemini"
    gemini.assert_called_once()
    openai.assert_not_called()
    ollama.assert_not_called()

def test_modo_auto_utiliza_openai_se_gemini_falhar(monkeypatch):
    monkeypatch.setenv("LLM_MODE", "AUTO")
    monkeypatch.setenv("LLM_FALLBACK_ORDER", "gemini,openai")

    with patch.object(
        client,
        "carregar_configuracoes",
        return_value={"modelo": "modelo-teste"}
    ), patch.object(
        client,
        "enviar_prompt_gemini",
        side_effect=RuntimeError("Gemini indisponível")
    ) as gemini, patch.object(
        client,
        "enviar_prompt_openai",
        return_value="Resposta OpenAI"
    ) as openai, patch.object(
        client,
        "enviar_prompt_ollama"
    ) as ollama:

        resposta = client.enviar_prompt_llm("Explica a Lei de Ohm.")

    assert resposta == "Resposta OpenAI"
    gemini.assert_called_once()
    openai.assert_called_once()
    ollama.assert_not_called()



def test_modo_manual_nao_faz_fallback(monkeypatch):
    monkeypatch.setenv("LLM_MODE", "MANUAL")
    monkeypatch.setenv("LLM_PROVIDER", "gemini")

    with patch.object(
        client,
        "carregar_configuracoes",
        return_value={"modelo": "modelo-teste"}
    ), patch.object(
        client,
        "enviar_prompt_gemini",
        side_effect=RuntimeError("Falha Gemini")
    ) as gemini, patch.object(
        client,
        "enviar_prompt_openai"
    ) as openai:

        with pytest.raises(RuntimeError, match="Nenhum provedor"):
            client.enviar_prompt_llm("Explica a Lei de Ohm.")

    gemini.assert_called_once()
    openai.assert_not_called()


def test_modo_nao_suportado(monkeypatch):
    monkeypatch.setenv("LLM_MODE", "OUTRO")

    with pytest.raises(ValueError, match="Modo de seleção"):
        client.enviar_prompt_llm("Teste")


# ==================================================
# TESTES DE EMBEDDINGS
# ==================================================

def test_configuracao_embedding_gemini(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "chave-teste")
    monkeypatch.setenv(
        "GEMINI_EMBEDDING_MODEL",
        "gemini-embedding-001"
    )

    config = client.carregar_configuracoes_embedding("gemini")

    assert config["provedor"] == "gemini"
    assert config["modelo"] == "gemini-embedding-001"


def test_embedding_com_provedor_manual_gemini(monkeypatch):
    monkeypatch.setenv("EMBEDDING_MODE", "MANUAL")
    monkeypatch.setenv("EMBEDDING_PROVIDER", "gemini")

    vetor_simulado = [0.1, 0.2, 0.3, 0.4]

    with patch.object(
        client,
        "carregar_configuracoes_embedding",
        return_value={
            "modelo": "gemini-embedding-001"
        }
    ), patch.object(
        client,
        "gerar_embedding_gemini",
        return_value=vetor_simulado
    ) as gemini:

        resultado = client.gerar_embedding_llm(
            "Lei de Ohm",
            tarefa="RETRIEVAL_QUERY"
        )

    assert resultado["provedor"] == "gemini"
    assert resultado["modelo"] == "gemini-embedding-001"
    assert resultado["dimensao"] == 4
    assert resultado["vetor"] == vetor_simulado
    assert resultado["tarefa"] == "RETRIEVAL_QUERY"

    gemini.assert_called_once()


def test_embedding_com_provedor_explicito(monkeypatch):
    monkeypatch.setenv("EMBEDDING_MODE", "MANUAL")
    monkeypatch.setenv("EMBEDDING_PROVIDER", "openai")

    vetor_simulado = [0.5, 0.6, 0.7]

    with patch.object(
        client,
        "carregar_configuracoes_embedding",
        return_value={"modelo": "modelo-gemini"}
    ), patch.object(
        client,
        "gerar_embedding_gemini",
        return_value=vetor_simulado
    ) as gemini, patch.object(
        client,
        "gerar_embedding_openai"
    ) as openai:

        resultado = client.gerar_embedding_llm(
            "Lei de Ohm",
            provedor="gemini"
        )

    assert resultado["provedor"] == "gemini"
    assert resultado["vetor"] == vetor_simulado

    gemini.assert_called_once()
    openai.assert_not_called()


def test_embedding_com_texto_vazio():
    with pytest.raises(ValueError, match="texto para embedding"):
        client.gerar_embedding_llm("")


def test_embedding_com_tarefa_invalida():
    with pytest.raises(ValueError, match="Tarefa de embedding"):
        client.gerar_embedding_llm(
            "Lei de Ohm",
            tarefa="TAREFA_INVALIDA"
        )


def test_llm_sem_credencial_gemini(monkeypatch):
    """Verifica o comportamento quando falta a chave API do Gemini."""

    monkeypatch.setenv("LLM_MODE", "MANUAL")
    monkeypatch.setenv("LLM_PROVIDER", "gemini")

    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("GEMINI_MODEL", "modelo-teste")

    with pytest.raises(
        client.LLMUnavailableError,
        match="Nenhum provedor de texto conseguiu responder"
    ):
        client.enviar_prompt_llm(
            "Explica a Lei de Ohm."
        )


def test_llm_com_timeout_gemini(monkeypatch):
    """Verifica o tratamento de timeout do provedor Gemini."""

    monkeypatch.setenv("LLM_MODE", "MANUAL")
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "chave-teste")
    monkeypatch.setenv("GEMINI_MODEL", "modelo-teste")

    def simular_timeout(prompt, configuracoes):
        raise TimeoutError("Tempo limite excedido")

    monkeypatch.setattr(
        client,
        "enviar_prompt_gemini",
        simular_timeout 
    )

    with pytest.raises(
        client.LLMUnavailableError,
        match="Nenhum provedor de texto conseguiu responder"
    ):
        client.enviar_prompt_llm("Explica a Lei de Ohm.")


def test_llm_com_falha_comunicacao_gemini(monkeypatch):
    """Verifica o tratamento de falha de comunicacao com Gemini."""

    monkeypatch.setenv("LLM_MODE", "MANUAL")
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "chave-teste")
    monkeypatch.setenv("GEMINI_MODEL", "modelo-teste")

    def simular_falha_comunicacao(prompt, configuracoes):
        raise ConnectionError("Falha de ligacao ao servidor")

    monkeypatch.setattr(
        client,
        "enviar_prompt_gemini",
        simular_falha_comunicacao
    )

    with pytest.raises(
        client.LLMUnavailableError,
        match="Nenhum provedor de texto conseguiu responder"
    ):
        client.enviar_prompt_llm("Explica a Lei de Ohm.")


def test_llm_com_falha_comunicacao_gemini(monkeypatch):
    """Verifica o tratamento de falha de comunicacao com Gemini."""

    monkeypatch.setenv("LLM_MODE", "MANUAL")
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "chave-teste")
    monkeypatch.setenv("GEMINI_MODEL", "modelo-teste")

    def simular_falha_comunicacao(prompt, configuracoes):
        raise ConnectionError("Falha de ligacao ao servidor")

    monkeypatch.setattr(
        client,
        "enviar_prompt_gemini",
        simular_falha_comunicacao
    )

    with pytest.raises(
        client.LLMUnavailableError,
        match="Nenhum provedor de texto conseguiu responder"
    ):
        client.enviar_prompt_llm("Explica a Lei de Ohm.")


def test_llm_com_resposta_vazia_gemini(monkeypatch):
    """Verifica o tratamento de resposta vazia do Gemini."""

    monkeypatch.setenv("LLM_MODE", "MANUAL")
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "chave-teste")
    monkeypatch.setenv("GEMINI_MODEL", "modelo-teste")

    def simular_resposta_vazia(prompt, configuracoes):
        return ""

    monkeypatch.setattr(
        client,
        "enviar_prompt_gemini",
        simular_resposta_vazia
    )

    with pytest.raises(
        client.LLMUnavailableError,
        match="Nenhum provedor de texto conseguiu responder"
    ):
        client.enviar_prompt_llm("Explica a Lei de Ohm.")


def test_llm_com_credencial_gemini_invalida(monkeypatch):
    """Verifica o tratamento de uma credencial Gemini invalida."""

    monkeypatch.setenv("LLM_MODE", "MANUAL")
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "chave-invalida-teste")
    monkeypatch.setenv("GEMINI_MODEL", "modelo-teste")

    def simular_erro_credencial(*args, **kwargs):
        raise RuntimeError("401 Unauthorized: API key invalid")

    monkeypatch.setattr(
        client,
        "enviar_prompt_gemini",
        simular_erro_credencial
    )

    with pytest.raises(
        client.LLMUnavailableError,
        match="Nenhum provedor de texto conseguiu responder"
    ):
        client.enviar_prompt_llm("Explica a Lei de Ohm.")