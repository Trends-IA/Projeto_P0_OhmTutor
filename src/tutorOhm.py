



def apresentar_tutor():
    """
    Apresenta o tutor virtual ao estudante.
    """

    mensagem = (
        "Olá! Sou o OhmTutor, o teu tutor virtual de Física. "
        "Vou acompanhar-te na aprendizagem da Lei de Ohm. "
        "Antes de começarmos, gostaria de conhecer-te."
    )

    return mensagem


def solicitar_identificacao():
    """
    Solicita o primeiro nome e o apelido do estudante.
    """

    return (
        "Como te chamas? "
        "Escreve o teu primeiro nome e o teu apelido, por favor."
    )



def iniciar_sessao(nome, apelido):
    """
    Inicia a sessão de aprendizagem do estudante.
    """

    nome = nome.strip()
    apelido = apelido.strip()

    if not nome or not apelido:
        raise ValueError(
            "O nome e o apelido são obrigatórios."
        )

    estudante = f"{nome} {apelido}"

    mensagem = (
        f"Olá, {estudante}! "
        "Bem-vindo ao OhmTutor, "
        "o teu tutor virtual de Eletricidade. "
        "Estou aqui para te ajudar a compreender "
        "a Lei de Ohm. Vamos começar?"
    )

    return mensagem


def verificar_continuacao(escolha):
    """
    Verifica se o estudante pretende continuar
    ou encerrar a sessão.
    """

    escolha = escolha.strip().lower()

    if escolha in ["sim", "s"]:
        return "continuar"

    elif escolha in ["nao", "não", "n"]:
        return "encerrar"

    else:
        return "opcao_invalida"

