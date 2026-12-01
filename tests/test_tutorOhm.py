
import pytest

from tutorOhm import (
    apresentar_tutor,
    solicitar_identificacao,
    iniciar_sessao,
    verificar_continuacao
)


# --------------------------------------------------
# TESTES: apresentar_tutor()
# --------------------------------------------------

def test_apresentar_tutor():
    resultado = apresentar_tutor()

    assert isinstance(resultado, str)
    assert "Olá!" in resultado
    assert "OhmTutor" in resultado
    assert "Lei de Ohm" in resultado


# --------------------------------------------------
# TESTES: solicitar_identificacao()
# --------------------------------------------------

def test_solicitar_identificacao():
    resultado = solicitar_identificacao()

    assert isinstance(resultado, str)
    assert "primeiro nome" in resultado
    assert "apelido" in resultado


# --------------------------------------------------
# TESTES: iniciar_sessao()
# --------------------------------------------------

def test_iniciar_sessao_nome_valido():
    resultado = iniciar_sessao("Dulcio", "Timoteo")

    assert "Olá, Dulcio Timoteo!" in resultado
    assert "OhmTutor" in resultado
    assert "Lei de Ohm" in resultado


def test_iniciar_sessao_remove_espacos():
    resultado = iniciar_sessao("  Dulcio  ", " Timoteo ")

    assert "Olá, Dulcio Timoteo!" in resultado


@pytest.mark.parametrize(
    "nome, apelido",
    [
        ("", "Timoteo"),
        ("Dulcio", ""),
        ("", ""),
        ("   ", "Timoteo"),
        ("Dulcio", "   ")
    ]
)
def test_iniciar_sessao_dados_vazios(nome, apelido):
    with pytest.raises(ValueError):
        iniciar_sessao(nome, apelido)


@pytest.mark.parametrize(
    "nome, apelido",
    [
        (None, "Timoteo"),
        ("Dulcio", None),
        (123, "Timoteo")
    ]
)
def test_iniciar_sessao_tipo_invalido(nome, apelido):
    with pytest.raises(TypeError):
        iniciar_sessao(nome, apelido)


# --------------------------------------------------
# TESTES: verificar_continuacao()
# --------------------------------------------------

@pytest.mark.parametrize(
    "escolha",
    ["sim", "Sim", "SIM", "s", "S"]
)
def test_verificar_continuacao_resposta_positiva(escolha):
    assert verificar_continuacao(escolha) == "continuar"


@pytest.mark.parametrize(
    "escolha",
    ["nao", "não", "Nao", "Não", "n", "N"]
)
def test_verificar_continuacao_resposta_negativa(escolha):
    assert verificar_continuacao(escolha) == "encerrar"


@pytest.mark.parametrize(
    "escolha",
    ["talvez", "continuar", "1", ""]
)
def test_verificar_continuacao_opcao_invalida(escolha):
    assert verificar_continuacao(escolha) == "opcao_invalida"


def test_verificar_continuacao_remove_espacos():
    assert verificar_continuacao("  sim  ") == "continuar"


@pytest.mark.parametrize("escolha", [None, 123])
def test_verificar_continuacao_tipo_invalido(escolha):
    with pytest.raises(TypeError):
        verificar_continuacao(escolha)
