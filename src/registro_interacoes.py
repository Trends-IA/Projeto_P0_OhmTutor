import sqlite3
import os
from pathlib import Path
from datetime import datetime
import uuid
import json


# Localizar a raiz do projeto
BASE_DIR = Path(__file__).resolve().parents[1]

# Definir o caminho da base de dados
CAMINHO_BANCO = Path(
    os.getenv(
        "DATABASE_PATH",
        str(BASE_DIR / "data" / "ohmtutor.db")
    )
)


def inicializar_banco_dados():
    """
    Cria a base de dados e as tabelas do OhmTutor.
    """

    # Garantir que a pasta data existe
    CAMINHO_BANCO.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Estabelecer ligação à base de dados
    conexao = sqlite3.connect(CAMINHO_BANCO)

    cursor = conexao.cursor()

    # Criar tabela de sessões
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessoes (
            id_sessao TEXT PRIMARY KEY,
            estudante TEXT NOT NULL,
            data_inicio TEXT NOT NULL,
            data_fim TEXT,
            estado TEXT NOT NULL
        )
    """)

    # Criar tabela de interações
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS interacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_sessao TEXT NOT NULL,
            data_hora TEXT NOT NULL,
            pergunta TEXT,
            resposta TEXT,
            analise TEXT,
            feedback TEXT,
            FOREIGN KEY (id_sessao)
                REFERENCES sessoes(id_sessao)
        )
    """)

    conexao.commit()
    conexao.close()

    return "Base de dados inicializada com sucesso!"


def registar_sessao(estudante):
    """
    Regista uma nova sessão de aprendizagem.
    """

    id_sessao = str(uuid.uuid4())

    data_inicio = datetime.now().isoformat(
        timespec="seconds"
    )

    conexao = sqlite3.connect(CAMINHO_BANCO)

    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO sessoes (
            id_sessao,
            estudante,
            data_inicio,
            estado
        )
        VALUES (?, ?, ?, ?)
    """, (
        id_sessao,
        estudante,
        data_inicio,
        "ativa"
    ))

    conexao.commit()
    conexao.close()

    return id_sessao


def registar_interacao(
    id_sessao,
    pergunta,
    resposta,
    analise,
    feedback
):
    """
    Regista uma interação entre o estudante e o OhmTutor.
    """

    data_hora = datetime.now().isoformat(
        timespec="seconds"
    )

    # Converter a análise (dicionário) em texto JSON
    analise_json = json.dumps(
        analise,
        ensure_ascii=False
    )

    conexao = sqlite3.connect(CAMINHO_BANCO)

    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO interacoes (
            id_sessao,
            data_hora,
            pergunta,
            resposta,
            analise,
            feedback
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        id_sessao,
        data_hora,
        pergunta,
        resposta,
        analise_json,
        feedback
    ))

    conexao.commit()

    id_interacao = cursor.lastrowid

    conexao.close()

    return id_interacao



def encerrar_sessao(id_sessao):
    """
    Regista o encerramento de uma sessão.
    """

    data_fim = datetime.now().isoformat(
        timespec="seconds"
    )

    conexao = sqlite3.connect(CAMINHO_BANCO)

    cursor = conexao.cursor()

    cursor.execute("""
        UPDATE sessoes
        SET data_fim = ?, estado = ?
        WHERE id_sessao = ? AND estado = ?
    """, (
        data_fim,
        "encerrada",
        id_sessao,
        "ativa"
    ))

    conexao.commit()

    sucesso = cursor.rowcount > 0

    conexao.close()

    return sucesso



def consultar_historico(id_sessao):
    """
    Recupera o histórico de interações de uma sessão.
    """

    conexao = sqlite3.connect(CAMINHO_BANCO)

    # Permitir aceder aos resultados pelo nome das colunas
    conexao.row_factory = sqlite3.Row

    cursor = conexao.cursor()

    cursor.execute("""
        SELECT
            id,
            data_hora,
            pergunta,
            resposta,
            analise,
            feedback
        FROM interacoes
        WHERE id_sessao = ?
        ORDER BY data_hora ASC, id ASC
    """, (id_sessao,))

    resultados = cursor.fetchall()

    conexao.close()

    historico = []

    for registo in resultados:

        historico.append({
            "id": registo["id"],
            "data_hora": registo["data_hora"],
            "pergunta": registo["pergunta"],
            "resposta": registo["resposta"],
            "analise": json.loads(registo["analise"])
                if registo["analise"] else None,
            "feedback": registo["feedback"]
        })

    return historico
