
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import faiss
import pytest

# Permitir importar módulos da pasta src
BASE_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = BASE_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import retrieval


# ==================================================
# DADOS DE TESTE
# ==================================================

@pytest.fixture
def dados_embeddings():
    return [
        {
            "pagina": 1,
            "texto": "A Lei de Ohm relaciona tensão, corrente e resistência.",
            "embedding": [1.0, 0.0, 0.0]
        },
        {
            "pagina": 2,
            "texto": "A resistência elétrica é medida em ohms.",
            "embedding": [0.0, 1.0, 0.0]
        },
        {
            "pagina": 3,
            "texto": "A potência elétrica é o produto da tensão pela corrente.",
            "embedding": [0.0, 0.0, 1.0]
        }
    ]


@pytest.fixture
def indice_teste(dados_embeddings):
    return retrieval.criar_indice(dados_embeddings)


# ==================================================
# TESTES DE CRIAÇÃO DO ÍNDICE
# ==================================================

def test_criar_indice(indice_teste, dados_embeddings):
    assert isinstance(indice_teste, faiss.IndexFlatIP)
    assert indice_teste.d == 3
    assert indice_teste.ntotal == len(dados_embeddings)


def test_criar_indice_normaliza_vetores():
    dados = [
        {
            "pagina": 1,
            "texto": "Texto A",
            "embedding": [3.0, 4.0]
        },
        {
            "pagina": 2,
            "texto": "Texto B",
            "embedding": [6.0, 8.0]
        }
    ]

    indice = retrieval.criar_indice(dados)

    vetores = indice.reconstruct_n(0, 2)

    normas = np.linalg.norm(vetores, axis=1)

    assert np.allclose(normas, [1.0, 1.0])


def test_criar_indice_com_embeddings_vazios():
    with pytest.raises(ValueError):
        retrieval.criar_indice([])


def test_criar_indice_com_dimensoes_inconsistentes():
    dados = [
        {
            "pagina": 1,
            "texto": "Texto A",
            "embedding": [1.0, 0.0]
        },
        {
            "pagina": 2,
            "texto": "Texto B",
            "embedding": [1.0, 0.0, 0.0]
        }
    ]

    with pytest.raises(ValueError):
        retrieval.criar_indice(dados)


# ==================================================
# TESTES DE RECUPERAÇÃO DE CONTEXTO
# ==================================================

def test_recuperar_contexto(indice_teste, dados_embeddings):
    with patch(
        "retrieval.gerar_embedding_pergunta",
        return_value=[1.0, 0.0, 0.0]
    ):
        resultados = retrieval.recuperar_contexto(
            "O que estabelece a Lei de Ohm?",
            indice_teste,
            dados_embeddings
        )

    assert len(resultados) >= 1
    assert resultados[0]["pagina"] == 1
    assert resultados[0]["texto"] == dados_embeddings[0]["texto"]


def test_recuperar_contexto_respeita_top_k(
    indice_teste,
    dados_embeddings
):
    with patch(
        "retrieval.gerar_embedding_pergunta",
        return_value=[1.0, 1.0, 1.0]
    ):
        resultados = retrieval.recuperar_contexto(
            "Pergunta de teste",
            indice_teste,
            dados_embeddings,
            top_k=2,
            limiar_similaridade=0.0
        )

    assert len(resultados) == 2


def test_recuperar_contexto_aplica_limiar(
    indice_teste,
    dados_embeddings
):
    with patch(
        "retrieval.gerar_embedding_pergunta",
        return_value=[1.0, 0.0, 0.0]
    ):
        resultados = retrieval.recuperar_contexto(
            "Pergunta de teste",
            indice_teste,
            dados_embeddings,
            limiar_similaridade=0.99
        )

    assert len(resultados) == 1
    assert resultados[0]["similaridade"] >= 0.99


def test_recuperar_contexto_dimensao_incompativel(
    indice_teste,
    dados_embeddings
):
    with patch(
        "retrieval.gerar_embedding_pergunta",
        return_value=[1.0, 0.0]
    ):
        with pytest.raises(ValueError, match="Dimensão incompatível"):
            retrieval.recuperar_contexto(
                "Pergunta de teste",
                indice_teste,
                dados_embeddings
            )


def test_recuperar_contexto_retorna_campos_esperados(
    indice_teste,
    dados_embeddings
):
    with patch(
        "retrieval.gerar_embedding_pergunta",
        return_value=[1.0, 0.0, 0.0]
    ):
        resultados = retrieval.recuperar_contexto(
            "Pergunta de teste",
            indice_teste,
            dados_embeddings
        )

    assert len(resultados) > 0

    resultado = resultados[0]

    assert "pagina" in resultado
    assert "texto" in resultado
    assert "similaridade" in resultado
    assert "indice" in resultado


# ==================================================
# TESTES DE ARMAZENAMENTO E CARREGAMENTO
# ==================================================

def test_guardar_indice(indice_teste, tmp_path):
    caminho = tmp_path / "dados" / "indice.faiss"

    retrieval.guardar_indice(indice_teste, caminho)

    assert caminho.exists()
    assert caminho.stat().st_size > 0


def test_carregar_indice(indice_teste, tmp_path):
    caminho = tmp_path / "indice.faiss"

    retrieval.guardar_indice(indice_teste, caminho)

    indice_carregado = retrieval.carregar_indice(caminho)

    assert isinstance(indice_carregado, faiss.Index)
    assert indice_carregado.d == indice_teste.d
    assert indice_carregado.ntotal == indice_teste.ntotal


def test_carregar_indice_ficheiro_inexistente(tmp_path):
    caminho = tmp_path / "inexistente.faiss"

    with pytest.raises(FileNotFoundError):
        retrieval.carregar_indice(caminho)


def test_persistencia_preserva_resultados(
    indice_teste,
    dados_embeddings,
    tmp_path
):
    caminho = tmp_path / "indice.faiss"

    retrieval.guardar_indice(indice_teste, caminho)

    indice_carregado = retrieval.carregar_indice(caminho)

    with patch(
        "retrieval.gerar_embedding_pergunta",
        return_value=[1.0, 0.0, 0.0]
    ):
        resultados = retrieval.recuperar_contexto(
            "Pergunta de teste",
            indice_carregado,
            dados_embeddings
        )

    assert len(resultados) > 0
    assert resultados[0]["pagina"] == 1
