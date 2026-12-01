
import json
import sqlite3
import pytest

import registro_interacoes as ri


@pytest.fixture
def banco_temporario(tmp_path, monkeypatch):
    """Cria uma base de dados isolada para cada teste."""

    caminho = tmp_path / "teste_ohmtutor.db"

    monkeypatch.setattr(
        ri,
        "CAMINHO_BANCO",
        caminho
    )

    ri.inicializar_banco_dados()

    return caminho


def test_inicializar_banco_dados(banco_temporario):
    assert banco_temporario.exists()

    conexao = sqlite3.connect(banco_temporario)
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
    """)

    tabelas = {linha[0] for linha in cursor.fetchall()}

    conexao.close()

    assert "sessoes" in tabelas
    assert "interacoes" in tabelas


def test_inicializar_banco_dados_mensagem(banco_temporario):
    resultado = ri.inicializar_banco_dados()

    assert resultado == "Base de dados inicializada com sucesso!"


def test_registar_sessao(banco_temporario):
    id_sessao = ri.registar_sessao("Dulcio Timoteo")

    assert isinstance(id_sessao, str)
    assert len(id_sessao) == 36

    conexao = sqlite3.connect(banco_temporario)
    cursor = conexao.cursor()

    cursor.execute(
        "SELECT estudante, estado FROM sessoes WHERE id_sessao = ?",
        (id_sessao,)
    )

    resultado = cursor.fetchone()
    conexao.close()

    assert resultado == ("Dulcio Timoteo", "ativa")


def test_registar_sessoes_ids_unicos(banco_temporario):
    id1 = ri.registar_sessao("Estudante 1")
    id2 = ri.registar_sessao("Estudante 2")

    assert id1 != id2


def test_registar_interacao(banco_temporario):
    id_sessao = ri.registar_sessao("Estudante Teste")

    analise = {
        "conceitos_corretos": ["Tensão elétrica"],
        "erros_identificados": [],
        "lacunas": ["Relação entre tensão e corrente"],
        "nivel_compreensao": "Intermédio"
    }

    id_interacao = ri.registar_interacao(
        id_sessao,
        "O que é a Lei de Ohm?",
        "Relaciona tensão, corrente e resistência.",
        analise,
        "Muito bem!"
    )

    assert isinstance(id_interacao, int)
    assert id_interacao > 0


def test_registar_interacao_preserva_json(banco_temporario):
    id_sessao = ri.registar_sessao("Estudante Teste")

    analise = {
        "conceitos_corretos": ["Resistência elétrica"],
        "nivel_compreensao": "Bom"
    }

    ri.registar_interacao(
        id_sessao,
        "Pergunta",
        "Resposta",
        analise,
        "Feedback"
    )

    conexao = sqlite3.connect(banco_temporario)
    cursor = conexao.cursor()

    cursor.execute(
        "SELECT analise FROM interacoes WHERE id_sessao = ?",
        (id_sessao,)
    )

    resultado = json.loads(cursor.fetchone()[0])
    conexao.close()

    assert resultado == analise


def test_registar_interacao_preserva_caracteres(banco_temporario):
    id_sessao = ri.registar_sessao("Estudante Teste")

    analise = {
        "conceitos_corretos": ["Tensão elétrica"],
        "nivel_compreensao": "Compreensão satisfatória"
    }

    ri.registar_interacao(
        id_sessao,
        "O que é tensão?",
        "É a diferença de potencial elétrico.",
        analise,
        "Excelente compreensão!"
    )

    historico = ri.consultar_historico(id_sessao)

    assert historico[0]["analise"] == analise
    assert historico[0]["feedback"] == "Excelente compreensão!"


def test_encerrar_sessao(banco_temporario):
    id_sessao = ri.registar_sessao("Estudante Teste")

    resultado = ri.encerrar_sessao(id_sessao)

    assert resultado is True

    conexao = sqlite3.connect(banco_temporario)
    cursor = conexao.cursor()

    cursor.execute(
        "SELECT estado, data_fim FROM sessoes WHERE id_sessao = ?",
        (id_sessao,)
    )

    estado, data_fim = cursor.fetchone()
    conexao.close()

    assert estado == "encerrada"
    assert data_fim is not None


def test_encerrar_sessao_inexistente(banco_temporario):
    resultado = ri.encerrar_sessao("id-inexistente")

    assert resultado is False


def test_encerrar_sessao_duas_vezes(banco_temporario):
    id_sessao = ri.registar_sessao("Estudante Teste")

    primeira = ri.encerrar_sessao(id_sessao)
    segunda = ri.encerrar_sessao(id_sessao)

    assert primeira is True
    assert segunda is False


def test_consultar_historico_vazio(banco_temporario):
    id_sessao = ri.registar_sessao("Estudante Teste")

    historico = ri.consultar_historico(id_sessao)

    assert historico == []


def test_consultar_historico(banco_temporario):
    id_sessao = ri.registar_sessao("Estudante Teste")

    analise = {
        "conceitos_corretos": ["Corrente elétrica"],
        "nivel_compreensao": "Bom"
    }

    ri.registar_interacao(
        id_sessao,
        "Pergunta 1",
        "Resposta 1",
        analise,
        "Feedback 1"
    )

    ri.registar_interacao(
        id_sessao,
        "Pergunta 2",
        "Resposta 2",
        analise,
        "Feedback 2"
    )

    historico = ri.consultar_historico(id_sessao)

    assert len(historico) == 2

    assert historico[0]["pergunta"] == "Pergunta 1"
    assert historico[1]["pergunta"] == "Pergunta 2"

    assert historico[0]["analise"] == analise
    assert historico[1]["feedback"] == "Feedback 2"


def test_consultar_historico_sessao_inexistente(banco_temporario):
    historico = ri.consultar_historico("id-inexistente")

    assert historico == []


def test_interacoes_associadas_a_sessao(banco_temporario):
    id1 = ri.registar_sessao("Estudante 1")
    id2 = ri.registar_sessao("Estudante 2")

    ri.registar_interacao(
        id1, "Pergunta 1", "Resposta 1", {}, "Feedback 1"
    )

    ri.registar_interacao(
        id2, "Pergunta 2", "Resposta 2", {}, "Feedback 2"
    )

    historico1 = ri.consultar_historico(id1)
    historico2 = ri.consultar_historico(id2)

    assert len(historico1) == 1
    assert len(historico2) == 1

    assert historico1[0]["pergunta"] == "Pergunta 1"
    assert historico2[0]["pergunta"] == "Pergunta 2"


def test_analise_none(banco_temporario):
    id_sessao = ri.registar_sessao("Estudante Teste")

    ri.registar_interacao(
        id_sessao,
        "Pergunta",
        "Resposta",
        None,
        "Feedback"
    )

    historico = ri.consultar_historico(id_sessao)

    assert historico[0]["analise"] is None
