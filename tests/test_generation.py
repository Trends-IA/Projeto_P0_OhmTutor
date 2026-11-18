
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

# Adicionar a pasta src ao caminho de pesquisa
BASE_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = BASE_DIR / "src"

sys.path.insert(0, str(SRC_DIR))

from generation import gerar_resposta


def test_contexto_vazio():
    """
    Verifica se o sistema trata corretamente a ausência de contexto.
    """

    resposta = gerar_resposta(
        "Qual é a relação entre temperatura e velocidade do vento?",
        []
    )

    assert resposta == (
        "Não foram encontrados elementos suficientes "
        "no documento para responder a esta pergunta."
    )


def test_contexto_valido():
    """
    Verifica se o sistema gera uma resposta quando existe contexto.
    """

    contexto = [
        {
            "pagina": 2,
            "texto": "A primeira lei de Ohm estabelece a relação entre tensão, corrente e resistência."
        }
    ]

    resposta_simulada = MagicMock()
    resposta_simulada.text = "A tensão é igual ao produto da corrente pela resistência."

    with patch(
        "generation.client.models.generate_content",
        return_value=resposta_simulada
    ) as mock_gemini:

        resposta = gerar_resposta(
            "Qual é a primeira lei de Ohm?",
            contexto
        )

        mock_gemini.assert_called_once()

    assert resposta == resposta_simulada.text


def test_contexto_valido_confirma_envio_do_prompt():
    """
    Verifica se a pergunta e o contexto são enviados ao Gemini.
    """

    contexto = [
        {
            "pagina": 2,
            "texto": "A resistência elétrica é a razão entre tensão e corrente."
        }
    ]

    resposta_simulada = MagicMock()
    resposta_simulada.text = "A resistência é a razão entre tensão e corrente."

    with patch(
        "generation.client.models.generate_content",
        return_value=resposta_simulada
    ) as mock_gemini:

        gerar_resposta(
            "O que é resistência elétrica?",
            contexto
        )

        argumentos = mock_gemini.call_args.kwargs

        assert "O que é resistência elétrica?" in argumentos["contents"]
        assert "resistência elétrica" in argumentos["contents"].lower()
