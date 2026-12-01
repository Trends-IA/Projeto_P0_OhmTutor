
import sys
from pathlib import Path

import pytest
from unittest.mock import patch

PASTA_SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(PASTA_SRC))

from generation import (
    gerar_pergunta,
    analisar_resposta,
    gerar_feedback
)

# =====================================================
# TESTES DA FUNÇÃO GERAR_PERGUNTA
# =====================================================

def test_pergunta_com_contexto_vazio():

    resposta = gerar_pergunta([])

    assert resposta == (
        "Não foram encontrados elementos suficientes "
        "no documento para elaborar uma questão."
    )


def test_pergunta_com_contexto_valido():

    contexto = [
        {
            "pagina": 2,
            "texto": (
                "A Lei de Ohm estabelece a relação entre "
                "tensão, corrente e resistência."
            )
        }
    ]

    resposta_simulada = "Como a tensão influencia a corrente?"

    with patch(
        "generation.enviar_prompt_llm",
        return_value=resposta_simulada
    ) as mock_llm:

        resposta = gerar_pergunta(contexto)

    mock_llm.assert_called_once()

    assert resposta == resposta_simulada


def test_pergunta_considera_historico():

    contexto = [
        {
            "pagina": 1,
            "texto": "A resistência elétrica relaciona tensão e corrente."
        }
    ]

    historico = [
        {
            "pergunta": "O que é resistência elétrica?",
            "resposta": "É a oposição à passagem da corrente.",
            "analise": {
                "nivel_compreensao": "Compreensão suficiente"
            },
            "feedback": "Muito bem!"
        }
    ]

    with patch(
        "generation.enviar_prompt_llm",
        return_value="Nova pergunta socrática."
    ) as mock_llm:

        resposta = gerar_pergunta(contexto, historico)

        prompt = mock_llm.call_args.args[0]

    assert resposta == "Nova pergunta socrática."
    assert "O que é resistência elétrica?" in prompt
    assert "Muito bem!" in prompt


# =====================================================
# TESTES DA FUNÇÃO ANALISAR_RESPOSTA
# =====================================================

def test_analise_com_contexto_vazio():

    resultado = analisar_resposta(
        "O que é a Lei de Ohm?",
        "É uma relação física.",
        []
    )

    assert "erro" in resultado


def test_analise_com_resposta_vazia():

    contexto = [
        {
            "pagina": 1,
            "texto": "A Lei de Ohm relaciona tensão, corrente e resistência."
        }
    ]

    resultado = analisar_resposta(
        "O que é a Lei de Ohm?",
        "",
        contexto
    )

    assert resultado["nivel_compreensao"] == "Não demonstrado"
    assert resultado["conceitos_corretos"] == []
    assert resultado["erros_identificados"] == []
    assert resultado["lacunas"]


def test_analise_com_json_valido():

    contexto = [
        {
            "pagina": 1,
            "texto": "A Lei de Ohm estabelece V = R × I."
        }
    ]

    json_simulado = """
    {
        "conceitos_corretos": ["Relaciona tensão e corrente."],
        "erros_identificados": [],
        "lacunas": [],
        "possiveis_concecoes_alternativas": [],
        "conhecimentos_complementares": [],
        "nivel_compreensao": "Compreensão suficiente"
    }
    """

    with patch(
        "generation.enviar_prompt_llm",
        return_value=json_simulado
    ):

        resultado = analisar_resposta(
            "O que estabelece a Lei de Ohm?",
            "V = R × I.",
            contexto
        )

    assert resultado["nivel_compreensao"] == "Compreensão suficiente"
    assert len(resultado["conceitos_corretos"]) == 1
    assert resultado["erros_identificados"] == []


def test_analise_com_json_invalido():

    contexto = [
        {
            "pagina": 1,
            "texto": "A Lei de Ohm relaciona tensão, corrente e resistência."
        }
    ]

    with patch(
        "generation.enviar_prompt_llm",
        return_value="Resposta sem formato JSON."
    ):

        with pytest.raises(ValueError):
            analisar_resposta(
                "O que é a Lei de Ohm?",
                "É uma relação física.",
                contexto
            )


def test_analise_com_campo_obrigatorio_em_falta():

    contexto = [
        {
            "pagina": 1,
            "texto": "A Lei de Ohm relaciona tensão e corrente."
        }
    ]

    json_incompleto = """
    {
        "conceitos_corretos": [],
        "erros_identificados": [],
        "nivel_compreensao": "Compreensão parcial"
    }
    """

    with patch(
        "generation.enviar_prompt_llm",
        return_value=json_incompleto
    ):

        with pytest.raises(ValueError):
            analisar_resposta(
                "O que é a Lei de Ohm?",
                "Resposta.",
                contexto
            )


# =====================================================
# TESTES DA FUNÇÃO GERAR_FEEDBACK
# =====================================================

def test_feedback_com_analise_vazia():

    resposta = gerar_feedback({})

    assert "Não foi possível analisar" in resposta


def test_feedback_com_erro_na_analise():

    analise = {
        "erro": "Não existem elementos suficientes para avaliar."
    }

    resposta = gerar_feedback(analise)

    assert resposta == analise["erro"]


def test_feedback_com_analise_valida():

    analise = {
        "conceitos_corretos": [
            "Identificou corretamente a relação entre tensão e corrente."
        ],
        "erros_identificados": [],
        "lacunas": [],
        "possiveis_concecoes_alternativas": [],
        "conhecimentos_complementares": [],
        "nivel_compreensao": "Compreensão suficiente"
    }

    resposta_simulada = "Muito bem! Demonstraste compreender a relação."

    with patch(
        "generation.enviar_prompt_llm",
        return_value=resposta_simulada
    ) as mock_llm:

        resposta = gerar_feedback(analise)

    mock_llm.assert_called_once()

    assert resposta == resposta_simulada
