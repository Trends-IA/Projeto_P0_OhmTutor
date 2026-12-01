from pypdf import PdfReader
from pathlib import Path
import re
from langchain_text_splitters import RecursiveCharacterTextSplitter

### Processamento dos documentos


def carregar_pdf(caminho_pdf):
    '''
    Carrega um documento pdf.
    Args: 
      caminho_pdf (str): Caminho do ficheiro pdf
    Returns:
      PdfReader: Objeto que permite aceder às páginas do pdf
    '''
    caminho = Path(caminho_pdf)
    if not caminho.exists():
        raise FileNotFoundError(
            f"Documento não encontrado: {caminho}")
    leitor = PdfReader(caminho)

    return leitor


def extrair_texto(leitor_pdf):
    """
    Extrai o texto de todas as páginas de um PDF.

    Args:
        leitor_pdf: Objeto PDF carregado pela função carregar_pdf().

    Returns:
        list: Lista com o texto de cada página.
    """

    textos_paginas = []

    for numero, pagina in enumerate(leitor_pdf.pages, start=1):

        texto = pagina.extract_text()

        if texto is None:
            texto = ""

        textos_paginas.append({
            "pagina": numero,
            "texto": texto
        })

    return textos_paginas






def limpar_texto(textos_paginas):
    """
    Limpa e normaliza o texto extraído das páginas do PDF.

    Args:
        textos_paginas (list): Lista com o texto e número de cada página.

    Returns:
        list: Lista com os textos limpos, preservando a numeração das páginas.
    """

    textos_limpos = []

    for item in textos_paginas:

        texto = item["texto"]

        # Substituir tabulações e quebras de linha por espaços
        texto = re.sub(r'\s+', ' ', texto)

        # Remover espaços no início e no fim
        texto = texto.strip()

        textos_limpos.append({
            "pagina": item["pagina"],
            "texto": texto
        })

    return textos_limpos





def dividir_chunks(textos_paginas, chunk_size=1000, chunk_overlap=150):
    """
    Divide os textos das páginas em chunks.

    Args:
        textos_paginas (list): Lista de textos limpos por página.
        chunk_size (int): Tamanho máximo de cada chunk.
        chunk_overlap (int): Sobreposição entre chunks.

    Returns:
        list: Lista de chunks com a respetiva página de origem.
    """

    # Validar o tamanho dos chunks
    if not isinstance(chunk_size, int) or isinstance(chunk_size, bool) or chunk_size <= 0:
        raise ValueError("chunk_size deve ser um número inteiro positivo.")

    # Validar a sobreposição
    if (
        not isinstance(chunk_overlap, int)
        or isinstance(chunk_overlap, bool)
        or chunk_overlap < 0
        or chunk_overlap >= chunk_size
    ):
        raise ValueError(
            "chunk_overlap deve ser um inteiro não negativo e menor que chunk_size."
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = []

    for item in textos_paginas:
        texto = item["texto"]

        segmentos = splitter.split_text(texto)

        for segmento in segmentos:
            chunks.append({
                "pagina": item["pagina"],
                "texto": segmento
            })

    return chunks
