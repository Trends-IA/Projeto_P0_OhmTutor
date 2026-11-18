
import json
from pathlib import Path

from client import gerar_embedding_llm


# Geração de embeddings dos documentos
def gerar_embedding(texto, provedor=None):
    """
    Transforma um texto num vetor numérico
    utilizando o provedor de embeddings configurado.

    Args:
        texto (str): Texto que será transformado.
        provedor (str): Provedor opcional (gemini, openai ou ollama).

    Returns:
        list: Vetor numérico do texto.
    """

    resultado = gerar_embedding_llm(
        texto=texto,
        tarefa="RETRIEVAL_DOCUMENT",
        provedor=provedor
    )

    return resultado["vetor"]


def guardar_embeddings(dados, caminho):
    """
    Guarda os chunks e respetivos embeddings num ficheiro JSON.
    """

    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)

    with open(caminho, "w", encoding="utf-8") as ficheiro:
        json.dump(dados, ficheiro, ensure_ascii=False)

    print(f"Embeddings guardados em: {caminho}")


def gerar_embedding_pergunta(texto, provedor=None):
    """
    Gera embedding para uma pergunta de pesquisa.
    """

    resultado = gerar_embedding_llm(
        texto=texto,
        tarefa="RETRIEVAL_QUERY",
        provedor=provedor
    )

    return resultado["vetor"]


def carregar_embeddings(caminho):
    """
    Carrega os chunks e respetivos embeddings
    de um ficheiro JSON.
    """

    caminho = Path(caminho)

    if not caminho.exists():
        raise FileNotFoundError(
            f"Ficheiro de embeddings não encontrado: {caminho}"
        )

    with open(caminho, "r", encoding="utf-8") as ficheiro:
        dados = json.load(ficheiro)

    if not isinstance(dados, list):
        raise ValueError(
            "O ficheiro de embeddings deve conter uma lista."
        )

    if not dados:
        raise ValueError(
            "O ficheiro de embeddings está vazio."
        )

    return dados
