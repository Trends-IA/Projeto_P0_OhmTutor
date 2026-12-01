
import sys
import uuid
from pathlib import Path

from flask import (
    Flask,
    render_template,
    request,
    session,
    jsonify
)

# ============================================
# 1. CONFIGURAÇÃO DOS CAMINHOS
# ============================================

PASTA_PROJETO = Path(__file__).resolve().parent
PASTA_SRC = PASTA_PROJETO / "src"

sys.path.insert(0, str(PASTA_SRC))
from client import LLMUnavailableError

# ============================================
# 2. IMPORTAR OS MÓDULOS DO TUTOR
# ============================================

from tutorOhm import (
    apresentar_tutor,
    solicitar_identificacao,
    iniciar_sessao,
    verificar_continuacao
)
from embeddings import carregar_embeddings
from registro_interacoes import (
    inicializar_banco_dados,
    registar_sessao,
    registar_interacao,
    encerrar_sessao as encerrar_sessao_db
)
from retrieval import (
    carregar_indice,
    recuperar_contexto
)

from generation import (
    gerar_pergunta,
    analisar_resposta,
    gerar_feedback
)


# ============================================
# 3. CONFIGURAR A APLICAÇÃO FLASK
# ============================================

app = Flask(__name__)

app.secret_key = "ohmtutor_chave_temporaria"

# Armazenamento temporário das sessões
sessoes_ativas = {}


# ============================================
# 3.1. TRATAMENTO DE INDISPONIBILIDADE DO LLM
# ============================================

@app.errorhandler(LLMUnavailableError)
def tratar_llm_indisponivel(erro):

    app.logger.error(
        "Os provedores de texto estão indisponíveis."
    )

    return jsonify({
        "erro": (
            "O serviço de apoio à aprendizagem está "
            "temporariamente indisponível. "
            "Tenta novamente dentro de alguns instantes."
        ),
        "input_enabled": True
    }), 503

# ============================================
# 4. CARREGAR OS RECURSOS DO SISTEMA
# ============================================
# Inicializar a base de dados
inicializar_banco_dados()
dados_guardados = carregar_embeddings(
    PASTA_PROJETO / "data" / "embeddings_lei_ohm.json"
)
indice = carregar_indice(
    PASTA_PROJETO / "data" / "indice_faiss.bin"
)


# ============================================
# 5. PÁGINA PRINCIPAL
# ============================================

@app.route("/")
def inicio():

    return render_template("index.html")


# ============================================
# 6. INICIAR OU REINICIAR A CONVERSA
# ============================================

@app.route("/api/iniciar", methods=["GET"])
def api_iniciar():

    # Remover eventual sessão anterior
    id_anterior = session.get("id_sessao")

    if id_anterior:
        sessoes_ativas.pop(id_anterior, None)

    session.clear()

    # Definir a primeira etapa
    session["etapa"] = "identificacao"

    return jsonify({
        "mensagens": [
            {
                "tipo": "tutor",
                "texto": apresentar_tutor()
            },
            {
                "tipo": "tutor",
                "texto": solicitar_identificacao()
            }
        ],
        "input_enabled": True,
        "placeholder": "Escreve o teu primeiro nome e apelido..."
    })


# ============================================
# 7. PROCESSAR AS MENSAGENS DO ESTUDANTE
# ============================================

@app.route("/api/mensagem", methods=["POST"])
def api_mensagem():

    dados_requisicao = request.get_json(silent=True) or {}

    texto = dados_requisicao.get("mensagem", "").strip()

    if not texto:

        return jsonify({
            "mensagens": [
                {
                    "tipo": "tutor",
                    "texto": "Por favor, escreve uma mensagem."
                }
            ],
            "input_enabled": True
        }), 400

    etapa = session.get("etapa")

    # ========================================
    # ETAPA 1: IDENTIFICAÇÃO
    # ========================================

    if etapa == "identificacao":

        partes_nome = texto.split()

        if len(partes_nome) < 2:

            return jsonify({
                "mensagens": [
                    {
                        "tipo": "tutor",
                        "texto": (
                            "Preciso do teu primeiro nome e apelido. "
                            "Podes escrever novamente?"
                        )
                    }
                ],
                "input_enabled": True
            })

        nome = partes_nome[0]
        apelido = " ".join(partes_nome[1:])

        try:

            mensagem = iniciar_sessao(nome, apelido)

            session["nome"] = nome
            session["apelido"] = apelido
            session["etapa"] = "confirmacao"

            return jsonify({
                "mensagens": [
                    {
                        "tipo": "tutor",
                        "texto": mensagem
                    },
                    {
                        "tipo": "tutor",
                        "texto": (
                            "Queres começar a sessão de aprendizagem? "
                            "Responde Sim ou Não."
                        )
                    }
                ],
                "input_enabled": True,
                "placeholder": "Responde Sim ou Não..."
            })

        except ValueError as erro:

            return jsonify({
                "mensagens": [
                    {
                        "tipo": "tutor",
                        "texto": str(erro)
                    }
                ],
                "input_enabled": True
            })

    # ========================================
    # ETAPA 2: CONFIRMAÇÃO DO INÍCIO
    # ========================================

    elif etapa == "confirmacao":

        decisao = verificar_continuacao(texto)

        if decisao == "encerrar":

            session["etapa"] = "encerrada"

            return jsonify({
                "mensagens": [
                    {
                        "tipo": "tutor",
                        "texto": (
                            "Sem problemas! Obrigado pela visita. "
                            "Até breve!"
                        )
                    }
                ],
                "input_enabled": False,
                "restart": True
            })

        elif decisao == "opcao_invalida":

            return jsonify({
                "mensagens": [
                    {
                        "tipo": "tutor",
                        "texto": (
                            "Não consegui compreender a tua escolha. "
                            "Responde Sim ou Não, por favor."
                        )
                    }
                ],
                "input_enabled": True
            })

        # Recuperar o contexto sobre a Lei de Ohm
        pergunta_base = "Sobre a Lei de Ohm"

        contexto = recuperar_contexto(
            pergunta_base,
            indice,
            dados_guardados,
            top_k=3,
            limiar_similaridade=0.70
        )

        if not contexto:

            return jsonify({
                "mensagens": [
                    {
                        "tipo": "tutor",
                        "texto": (
                            "Não foi possível recuperar o material "
                            "didático. Tenta novamente mais tarde."
                        )
                    }
                ],
                "input_enabled": False
            }), 500

        # Gerar a primeira pergunta
        pergunta = gerar_pergunta(contexto)

        # Criar identificador da sessão
        id_sessao = registar_sessao(
            f"{session['nome']} {session['apelido']}"
                                    )

        # Guardar os dados da sessão
        sessoes_ativas[id_sessao] = {
            "nome": session["nome"],
            "apelido": session["apelido"],
            "pergunta": pergunta,
            "contexto": contexto,
            "historico": []
        }

        session["id_sessao"] = id_sessao
        session["etapa"] = "resposta"

        return jsonify({
            "mensagens": [
                {
                    "tipo": "tutor",
                    "texto": (
                        "Excelente! Vamos começar a aprender!"
                    )
                },
                {
                    "tipo": "tutor",
                    "texto": pergunta
                }
            ],
            "input_enabled": True,
            "placeholder": "Escreve aqui a tua resposta..."
        })

    # ========================================
    # ETAPA 3: RECEBER E ANALISAR A RESPOSTA
    # ========================================

    elif etapa == "resposta":

        id_sessao = session.get("id_sessao")

        if not id_sessao or id_sessao not in sessoes_ativas:

            session["etapa"] = "encerrada"

            return jsonify({
                "mensagens": [
                    {
                        "tipo": "tutor",
                        "texto": (
                            "A tua sessão não foi encontrada. "
                            "Vamos iniciar uma nova sessão."
                        )
                    }
                ],
                "input_enabled": False,
                "restart": True
            })

        dados = sessoes_ativas[id_sessao]

        pergunta = dados["pergunta"]
        contexto = dados["contexto"]

        # Analisar a resposta
        analise = analisar_resposta(
            pergunta,
            texto,
            contexto
        )

        # Gerar feedback pedagógico
        feedback = gerar_feedback(analise)
        registar_interacao(
            id_sessao,
            pergunta,
            texto,
            analise,
            feedback

        )

        # Guardar a interação no histórico
        interacao = {
            "pergunta": pergunta,
            "resposta": texto,
            "analise": analise,
            "feedback": feedback
        }

        dados["historico"].append(interacao)

        # Preparar a etapa seguinte
        session["etapa"] = "continuacao"

        return jsonify({
            "mensagens": [
                {
                    "tipo": "tutor",
                    "texto": feedback
                },
                {
                    "tipo": "tutor",
                    "texto": (
                        "Desejas continuar a aprendizagem? "
                        "Responde Sim ou Não."
                    )
                }
            ],
            "input_enabled": True,
            "placeholder": "Responde Sim ou Não..."
        })

    # ========================================
    # ETAPA 4: CONTINUAR OU ENCERRAR
    # ========================================

    elif etapa == "continuacao":

        decisao = verificar_continuacao(texto)

        if decisao == "encerrar":

            return encerrar_sessao()

        elif decisao == "opcao_invalida":

            return jsonify({
                "mensagens": [
                    {
                        "tipo": "tutor",
                        "texto": (
                            "Não consegui compreender a tua escolha. "
                            "Responde Sim ou Não, por favor."
                        )
                    }
                ],
                "input_enabled": True
            })

        id_sessao = session.get("id_sessao")

        if not id_sessao or id_sessao not in sessoes_ativas:

            session["etapa"] = "encerrada"

            return jsonify({
                "mensagens": [
                    {
                        "tipo": "tutor",
                        "texto": "A sessão já não está disponível."
                    }
                ],
                "input_enabled": False,
                "restart": True
            })

        dados = sessoes_ativas[id_sessao]

        # Gerar nova pergunta com base no histórico
        nova_pergunta = gerar_pergunta(
            dados["contexto"],
            dados["historico"]
        )

        # Actualizar a pergunta actual
        dados["pergunta"] = nova_pergunta

        session["etapa"] = "resposta"

        return jsonify({
            "mensagens": [
                {
                    "tipo": "tutor",
                    "texto": "Vamos continuar a aprender!"
                },
                {
                    "tipo": "tutor",
                    "texto": nova_pergunta
                }
            ],
            "input_enabled": True,
            "placeholder": "Escreve aqui a tua resposta..."
        })

    # ========================================
    # ETAPA 5: SESSÃO ENCERRADA
    # ========================================

    elif etapa == "encerrada":

        return jsonify({
            "mensagens": [
                {
                    "tipo": "tutor",
                    "texto": (
                        "Esta sessão terminou. "
                        "Podes iniciar uma nova sessão."
                        )
                }
            ],
            "input_enabled": False,
            "restart": True
        })

    # Estado não reconhecido
    return jsonify({
        "mensagens": [
            {
                "tipo": "tutor",
                "texto": (
                    "Ocorreu um problema com a sessão. "
                    "Vamos começar novamente."
                )
            }
        ],
        "input_enabled": False,
        "restart": True
    }), 400


# ============================================
# 8. ENCERRAR A SESSÃO
# ============================================


def encerrar_sessao():

    id_sessao = session.get("id_sessao")

    if id_sessao:
        # Atualizar o estado da sessão na base de dados
        encerrar_sessao_db(id_sessao)

        # Remover a sessão da memória
        sessoes_ativas.pop(id_sessao, None)

    session.clear()

    session["etapa"] = "encerrada"

    return jsonify({
        "mensagens": [
            {
                "tipo": "tutor",
                "texto": (
                    "Sessão terminada! Obrigado pela tua "
                    "participação. Esperamos que tenhas "
                    "aprendido algo novo sobre Eletricidade."
                )
            }
        ],
        "input_enabled": False,
        "restart": True
    })


# ============================================
# 9. EXECUTAR A APLICAÇÃO
# ============================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=8080,
        debug=True
    )