
import numpy as np
import faiss

from embeddings import gerar_embedding_pergunta
from pathlib import Path


# Pesquisa e recuperação de informação

def recuperar_contexto(
    pergunta,
    indice,
    dados_guardados,
    top_k=3,
    limiar_similaridade=0.70
):
    """
    Recupera os chunks mais relevantes para uma pergunta.

    Parâmetros:
        pergunta: pergunta do estudante.
        indice: índice vetorial FAISS.
        dados_guardados: lista de chunks e embeddings.
        top_k: número de chunks a recuperar.
        limiar_similaridade: similaridade mínima aceite.

    Retorna:
        Lista de chunks relevantes, com página e similaridade.
    """

    # Gerar embedding da pergunta com o mesmo provedor do índice
    vetor_pergunta = gerar_embedding_pergunta(
        pergunta,
        provedor="gemini"
    )

    # Converter para matriz NumPy
    vetor_busca = np.array(
        [vetor_pergunta],
        dtype="float32"
    )

    # Verificar compatibilidade dimensional
    if vetor_busca.shape[1] != indice.d:
        raise ValueError(
            f"Dimensão incompatível: pergunta={vetor_busca.shape[1]}, "
            f"índice={indice.d}"
        )

    # Normalizar vetor
    faiss.normalize_L2(vetor_busca)

    # Pesquisar no índice FAISS
    distancias, indices = indice.search(vetor_busca, top_k)

    # Organizar resultados
    resultados = []

    for posicao, indice_chunk in enumerate(indices[0]):

        if indice_chunk == -1:
            continue

        if distancias[0][posicao] < limiar_similaridade:
            continue

        chunk = dados_guardados[indice_chunk]

        resultados.append({
            "pagina": chunk["pagina"],
            "texto": chunk["texto"],
            "similaridade": float(distancias[0][posicao]),
            "indice": int(indice_chunk)
        })

    return resultados


def criar_indice(dados_guardados):
    """
    Cria um índice FAISS a partir dos embeddings armazenados.
    """

    vetores = np.array(
        [item["embedding"] for item in dados_guardados],
        dtype="float32"
    )

    # Verificar se os vetores possuem a mesma dimensão
    if vetores.ndim != 2:
        raise ValueError("Os embeddings possuem uma estrutura inválida.")

    faiss.normalize_L2(vetores)

    indice = faiss.IndexFlatIP(vetores.shape[1])

    indice.add(vetores)

    return indice


def guardar_indice(indice, caminho):
    """
    Guarda o índice FAISS em disco.
    """

    caminho = Path(caminho)

    caminho.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    dados_serializados = faiss.serialize_index(indice)

    with open(caminho, "wb") as ficheiro:
        ficheiro.write(dados_serializados.tobytes())

    print(f"Índice guardado em: {caminho}")


def carregar_indice(caminho):
    """
    Carrega um índice FAISS previamente guardado.
    """

    caminho = Path(caminho)

    if not caminho.exists():
        raise FileNotFoundError(
            f"Índice não encontrado: {caminho}"
        )

    with open(caminho, "rb") as ficheiro:
        dados = np.frombuffer(
            ficheiro.read(),
            dtype="uint8"
        )

    indice = faiss.deserialize_index(dados)

    return indice
