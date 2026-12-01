
import pytest
from pathlib import Path
from unittest.mock import Mock, patch

from document_processing import (
    carregar_pdf,
    extrair_texto,
    limpar_texto,
    dividir_chunks
)


# --------------------------------------------------
# TESTES: carregar_pdf()
# --------------------------------------------------

def test_carregar_pdf_ficheiro_inexistente(tmp_path):
    caminho = tmp_path / "inexistente.pdf"

    with pytest.raises(FileNotFoundError):
        carregar_pdf(caminho)


def test_carregar_pdf_valido(tmp_path):
    caminho = tmp_path / "documento.pdf"

    # Criar um PDF mínimo válido
    from pypdf import PdfWriter

    escritor = PdfWriter()
    escritor.add_blank_page(width=200, height=200)

    with open(caminho, "wb") as ficheiro:
        escritor.write(ficheiro)

    leitor = carregar_pdf(caminho)

    assert leitor is not None
    assert len(leitor.pages) == 1


def test_carregar_pdf_invalido(tmp_path):
    caminho = tmp_path / "invalido.pdf"
    caminho.write_text("Isto não é um PDF", encoding="utf-8")

    with pytest.raises(Exception):
        carregar_pdf(caminho)


# --------------------------------------------------
# TESTES: extrair_texto()
# --------------------------------------------------

def test_extrair_texto_completo():
    leitor = Mock()

    pagina1 = Mock()
    pagina1.extract_text.return_value = "Primeira página"

    pagina2 = Mock()
    pagina2.extract_text.return_value = "Segunda página"

    leitor.pages = [pagina1, pagina2]

    resultado = extrair_texto(leitor)

    assert len(resultado) == 2
    assert resultado[0] == {
        "pagina": 1,
        "texto": "Primeira página"
    }
    assert resultado[1] == {
        "pagina": 2,
        "texto": "Segunda página"
    }


def test_extrair_texto_pagina_sem_texto():
    leitor = Mock()

    pagina = Mock()
    pagina.extract_text.return_value = None

    leitor.pages = [pagina]

    resultado = extrair_texto(leitor)

    assert resultado == [
        {"pagina": 1, "texto": ""}
    ]


def test_extrair_texto_pdf_sem_paginas():
    leitor = Mock()
    leitor.pages = []

    resultado = extrair_texto(leitor)

    assert resultado == []


# --------------------------------------------------
# TESTES: limpar_texto()
# --------------------------------------------------

def test_limpar_texto_normaliza_espacos():
    dados = [
        {
            "pagina": 1,
            "texto": "  Lei\n de\t Ohm   "
        }
    ]

    resultado = limpar_texto(dados)

    assert resultado == [
        {
            "pagina": 1,
            "texto": "Lei de Ohm"
        }
    ]


def test_limpar_texto_preserva_numero_pagina():
    dados = [
        {"pagina": 3, "texto": "Texto da página"}
    ]

    resultado = limpar_texto(dados)

    assert resultado[0]["pagina"] == 3


def test_limpar_texto_texto_vazio():
    dados = [
        {"pagina": 1, "texto": ""}
    ]

    resultado = limpar_texto(dados)

    assert resultado == [
        {"pagina": 1, "texto": ""}
    ]


def test_limpar_texto_varias_paginas():
    dados = [
        {"pagina": 1, "texto": "Texto   um"},
        {"pagina": 2, "texto": "Texto\n dois"}
    ]

    resultado = limpar_texto(dados)

    assert len(resultado) == 2
    assert resultado[0]["texto"] == "Texto um"
    assert resultado[1]["texto"] == "Texto dois"


# --------------------------------------------------
# TESTES: dividir_chunks()
# --------------------------------------------------

def test_dividir_chunks_texto_curto():
    dados = [
        {
            "pagina": 1,
            "texto": "A primeira lei de Ohm relaciona tensão, corrente e resistência."
        }
    ]

    resultado = dividir_chunks(dados)

    assert len(resultado) == 1
    assert resultado[0]["pagina"] == 1
    assert "primeira lei de Ohm" in resultado[0]["texto"]


def test_dividir_chunks_texto_longo():
    texto = "Lei de Ohm. " * 300

    dados = [
        {"pagina": 1, "texto": texto}
    ]

    resultado = dividir_chunks(
        dados,
        chunk_size=200,
        chunk_overlap=30
    )

    assert len(resultado) > 1
    assert all(len(item["texto"]) <= 200 for item in resultado)


def test_dividir_chunks_preserva_pagina():
    dados = [
        {"pagina": 5, "texto": "Lei de Ohm. " * 100}
    ]

    resultado = dividir_chunks(
        dados,
        chunk_size=100,
        chunk_overlap=20
    )

    assert all(item["pagina"] == 5 for item in resultado)


def test_dividir_chunks_multiplas_paginas():
    dados = [
        {"pagina": 1, "texto": "Conteúdo da primeira página. " * 20},
        {"pagina": 2, "texto": "Conteúdo da segunda página. " * 20}
    ]

    resultado = dividir_chunks(
        dados,
        chunk_size=100,
        chunk_overlap=20
    )

    paginas = {item["pagina"] for item in resultado}

    assert paginas == {1, 2}


def test_dividir_chunks_texto_vazio():
    dados = [
        {"pagina": 1, "texto": ""}
    ]

    resultado = dividir_chunks(dados)

    assert resultado == []


def test_dividir_chunks_parametros_invalidos():
    dados = [
        {"pagina": 1, "texto": "Texto de teste"}
    ]

    with pytest.raises(ValueError):
        dividir_chunks(
            dados,
            chunk_size=100,
            chunk_overlap=100
        )
