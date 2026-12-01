
import sys
import json
from pathlib import Path
from unittest.mock import patch

import pytest

# Permitir importar módulos da pasta src
BASE_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = BASE_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import embeddings


# ==================================================
# TESTES DE GERAÇÃO DE EMBEDDINGS
# ==================================================

def test_gerar_embedding():
    vetor_simulado = [0.1, 0.2, 0.3]

    with patch(
        "embeddings.gerar_embedding_llm",
        return_value={"vetor": vetor_simulado}
    ) as mock_embedding:

        resultado = embeddings.gerar_embedding(
            "A Lei de Ohm relaciona tensão, corrente e resistência."
        )

    assert resultado == vetor_simulado
    mock_embedding.assert_called_once_with(
        texto="A Lei de Ohm relaciona tensão, corrente e resistência.",
        tarefa="RETRIEVAL_DOCUMENT",
        provedor=None
    )


def test_gerar_embedding_com_provedor_explicito():
    vetor_simulado = [0.4, 0.5, 0.6]

    with patch(
        "embeddings.gerar_embedding_llm",
        return_value={"vetor": vetor_simulado}
    ) as mock_embedding:

        resultado = embeddings.gerar_embedding(
            "Lei de Ohm",
            provedor="gemini"
        )

    assert resultado == vetor_simulado
    mock_embedding.assert_called_once_with(
        texto="Lei de Ohm",
        tarefa="RETRIEVAL_DOCUMENT",
        provedor="gemini"
    )


def test_gerar_embedding_pergunta():
    vetor_simulado = [0.7, 0.8, 0.9]

    with patch(
        "embeddings.gerar_embedding_llm",
        return_value={"vetor": vetor_simulado}
    ) as mock_embedding:

        resultado = embeddings.gerar_embedding_pergunta(
            "O que estabelece a Lei de Ohm?"
        )

    assert resultado == vetor_simulado
    mock_embedding.assert_called_once_with(
        texto="O que estabelece a Lei de Ohm?",
        tarefa="RETRIEVAL_QUERY",
        provedor=None
    )


def test_gerar_embedding_pergunta_com_provedor():
    vetor_simulado = [0.2, 0.3, 0.4]

    with patch(
        "embeddings.gerar_embedding_llm",
        return_value={"vetor": vetor_simulado}
    ) as mock_embedding:

        resultado = embeddings.gerar_embedding_pergunta(
            "O que é resistência elétrica?",
            provedor="gemini"
        )

    assert resultado == vetor_simulado
    mock_embedding.assert_called_once_with(
        texto="O que é resistência elétrica?",
        tarefa="RETRIEVAL_QUERY",
        provedor="gemini"
    )


# ==================================================
# TESTES DE ARMAZENAMENTO
# ==================================================

def test_guardar_embeddings(tmp_path):
    dados = [
        {
            "pagina": 1,
            "texto": "A Lei de Ohm relaciona tensão e corrente.",
            "embedding": [0.1, 0.2, 0.3]
        }
    ]

    caminho = tmp_path / "dados" / "embeddings.json"

    embeddings.guardar_embeddings(dados, caminho)

    assert caminho.exists()

    with open(caminho, "r", encoding="utf-8") as ficheiro:
        dados_guardados = json.load(ficheiro)

    assert dados_guardados == dados


def test_guardar_embeddings_preserva_caracteres():
    dados = [
        {
            "pagina": 1,
            "texto": "A tensão elétrica é medida em volts."
        }
    ]

    with patch("embeddings.Path.mkdir"), patch(
        "builtins.open",
        create=True
    ) as mock_open:

        # O armazenamento real será validado no teste anterior.
        # Aqui verificamos a configuração de codificação e JSON.
        mock_ficheiro = mock_open.return_value.__enter__.return_value

        embeddings.guardar_embeddings(
            dados,
            Path("pasta_teste") / "dados.json"
        )

        mock_open.assert_called_once()
        assert mock_open.call_args.kwargs["encoding"] == "utf-8"


# ==================================================
# TESTES DE CARREGAMENTO
# ==================================================

def test_carregar_embeddings(tmp_path):
    dados = [
        {
            "pagina": 1,
            "texto": "Primeira lei de Ohm.",
            "embedding": [0.1, 0.2, 0.3]
        }
    ]

    caminho = tmp_path / "embeddings.json"
    caminho.write_text(
        json.dumps(dados, ensure_ascii=False),
        encoding="utf-8"
    )

    resultado = embeddings.carregar_embeddings(caminho)

    assert resultado == dados


def test_carregar_embeddings_ficheiro_inexistente(tmp_path):
    caminho = tmp_path / "inexistente.json"

    with pytest.raises(FileNotFoundError):
        embeddings.carregar_embeddings(caminho)


def test_carregar_embeddings_lista_vazia(tmp_path):
    caminho = tmp_path / "vazio.json"
    caminho.write_text("[]", encoding="utf-8")

    with pytest.raises(ValueError, match="está vazio"):
        embeddings.carregar_embeddings(caminho)


def test_carregar_embeddings_estrutura_invalida(tmp_path):
    caminho = tmp_path / "invalido.json"
    caminho.write_text('{"texto": "Lei de Ohm"}', encoding="utf-8")

    with pytest.raises(ValueError, match="deve conter uma lista"):
        embeddings.carregar_embeddings(caminho)


def test_carregar_embeddings_json_invalido(tmp_path):
    caminho = tmp_path / "json_invalido.json"
    caminho.write_text("{conteudo invalido", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        embeddings.carregar_embeddings(caminho)
