
import os
import logging
import requests

from pathlib import Path
from dotenv import load_dotenv
class LLMUnavailableError(RuntimeError):
    """
    Indica que nenhum provedor de texto conseguiu responder.
    """
    pass



# ==================================================
# CONFIGURAÇÕES GERAIS
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger("OhmTutor")


PROVEDORES_SUPORTADOS = {"ollama", "gemini", "openai"}


# ==================================================
# CONFIGURAÇÕES DE GERAÇÃO DE TEXTO
# ==================================================

def carregar_configuracoes(provedor=None):
    """
    Carrega as configurações de um provedor de geração de texto.
    """

    if provedor is None:
        provedor = os.getenv("LLM_PROVIDER", "ollama")

    provedor = provedor.strip().lower()

    if provedor == "ollama":

        configuracoes = {
            "provedor": "ollama",
            "host": os.getenv("OLLAMA_HOST"),
            "modelo": os.getenv("OLLAMA_MODEL")
        }

        if not configuracoes["host"]:
            raise ValueError("OLLAMA_HOST não configurado.")

        if not configuracoes["modelo"]:
            raise ValueError("OLLAMA_MODEL não configurado.")

    elif provedor == "gemini":

        configuracoes = {
            "provedor": "gemini",
            "api_key": os.getenv("GEMINI_API_KEY"),
            "modelo": os.getenv("GEMINI_MODEL")
        }

        if not configuracoes["api_key"]:
            raise ValueError("GEMINI_API_KEY não configurada.")

        if not configuracoes["modelo"]:
            raise ValueError("GEMINI_MODEL não configurado.")

    elif provedor == "openai":

        configuracoes = {
            "provedor": "openai",
            "api_key": os.getenv("OPENAI_API_KEY"),
            "modelo": os.getenv("OPENAI_MODEL")
        }

        if not configuracoes["api_key"]:
            raise ValueError("OPENAI_API_KEY não configurada.")

        if not configuracoes["modelo"]:
            raise ValueError("OPENAI_MODEL não configurado.")

    else:
        raise ValueError(f"Provedor não suportado: {provedor}")

    return configuracoes


# ==================================================
# COMUNICAÇÃO COM OPENAI — TEXTO
# ==================================================

def enviar_prompt_openai(prompt, configuracoes=None):
    from openai import OpenAI

    if configuracoes is None:
        configuracoes = carregar_configuracoes("openai")

    cliente = OpenAI(
        api_key=configuracoes["api_key"],
        timeout=60.0,
        max_retries=1
    )

    resposta = cliente.responses.create(
        model=configuracoes["modelo"],
        input=prompt
    )

    if not resposta.output_text:
        raise RuntimeError(
            "A OpenAI não devolveu conteúdo textual."
        )

    return resposta.output_text


# ==================================================
# COMUNICAÇÃO COM GEMINI — TEXTO
# ==================================================

def enviar_prompt_gemini(prompt, configuracoes=None):

    from google import genai
    from google.genai import types

    if configuracoes is None:
        configuracoes = carregar_configuracoes("gemini")

    cliente = genai.Client(
        api_key=configuracoes["api_key"],
        http_options=types.HttpOptions(
            timeout=30000
        )
    )

    resposta = cliente.models.generate_content(
        model=configuracoes["modelo"],
        contents=prompt
    )

    if not resposta.text:
        raise RuntimeError(
            "O Gemini não devolveu conteúdo textual."
        )

    return resposta.text


# ==================================================
# COMUNICAÇÃO COM OLLAMA — TEXTO
# ==================================================

def enviar_prompt_ollama(prompt, configuracoes=None):

    if configuracoes is None:
        configuracoes = carregar_configuracoes("ollama")

    host = configuracoes["host"].rstrip("/")
    url = f"{host}/api/generate"

    dados = {
        "model": configuracoes["modelo"],
        "prompt": prompt,
        "stream": False
    }

    resposta = requests.post(
        url,
        json=dados,
        timeout=(10, 120),
        verify=True
    )

    resposta.raise_for_status()

    resultado = resposta.json()
    texto = resultado.get("response")

    if not texto:
        raise RuntimeError(
            "O Ollama não devolveu conteúdo textual."
        )

    return texto


# ==================================================
# SELEÇÃO AUTOMÁTICA DE PROVEDORES DE TEXTO
# ==================================================

def enviar_prompt_llm(prompt):
    """
    Envia um prompt utilizando o primeiro provedor disponível.

    Modo AUTO:
        Tenta os provedores pela ordem definida em
        LLM_FALLBACK_ORDER.

    Modo MANUAL:
        Utiliza exclusivamente o provedor definido em
        LLM_PROVIDER.
    """

    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("O prompt não pode estar vazio.")

    modo = os.getenv("LLM_MODE", "manual").strip().lower()

    if modo == "auto":

        provedores = os.getenv(
            "LLM_FALLBACK_ORDER",
            "ollama,gemini,openai"
        )

        ordem_provedores = [
            p.strip().lower()
            for p in provedores.split(",")
            if p.strip()
        ]

    elif modo == "manual":

        provedor = os.getenv(
            "LLM_PROVIDER", "ollama"
        ).strip().lower()

        ordem_provedores = [provedor]

    else:
        raise ValueError(
            f"Modo de seleção de texto não suportado: {modo}"
        )

    # Remove provedores duplicados, preservando a ordem.
    ordem_provedores = list(dict.fromkeys(ordem_provedores))

    funcoes_provedores = {
        "ollama": enviar_prompt_ollama,
        "gemini": enviar_prompt_gemini,
        "openai": enviar_prompt_openai
    }

    erros = []

    for provedor in ordem_provedores:

        funcao = funcoes_provedores.get(provedor)

        if funcao is None:
            erros.append(
                f"{provedor}: provedor não reconhecido."
            )
            continue

        try:
            configuracoes = carregar_configuracoes(provedor)

            logger.info(
                "A tentar utilizar o provedor de texto: %s",
                provedor
            )

            resposta = funcao(prompt, configuracoes)

            if not isinstance(resposta, str) or not resposta.strip():
                raise RuntimeError(
                    "O modelo devolveu uma resposta vazia ou inválida."
                )

            logger.info(
                "Resposta de texto obtida através de: %s | Modelo: %s",
                provedor,
                configuracoes["modelo"]
            )

            return resposta

        except Exception as erro:

            erros.append(f"{provedor}: {erro}")

            logger.warning(
                "Falha no provedor de texto %s: %s",
                provedor,
                erro
            )

    logger.error(
        "Todos os provedores de texto falharam. Detalhes: %s",
        " | ".join(erros)
    )

    raise LLMUnavailableError(
        "Nenhum provedor de texto conseguiu responder.\n"
        + "\n".join(erros)
    )

# ==================================================
# CONFIGURAÇÕES DE EMBEDDINGS
# ==================================================

def carregar_configuracoes_embedding(provedor):
    """
    Carrega as configurações específicas de embeddings.

    Os modelos de embeddings são independentes dos
    modelos utilizados para geração de texto.
    """

    provedor = provedor.strip().lower()

    if provedor == "gemini":

        configuracoes = {
            "provedor": "gemini",
            "api_key": os.getenv("GEMINI_API_KEY"),
            "modelo": os.getenv(
                "GEMINI_EMBEDDING_MODEL",
                "gemini-embedding-001"
            )
        }

        if not configuracoes["api_key"]:
            raise ValueError(
                "GEMINI_API_KEY não configurada."
            )

    elif provedor == "openai":

        configuracoes = {
            "provedor": "openai",
            "api_key": os.getenv("OPENAI_API_KEY"),
            "modelo": os.getenv("OPENAI_EMBEDDING_MODEL")
        }

        if not configuracoes["api_key"]:
            raise ValueError(
                "OPENAI_API_KEY não configurada."
            )

        if not configuracoes["modelo"]:
            raise ValueError(
                "OPENAI_EMBEDDING_MODEL não configurado."
            )

    elif provedor == "ollama":

        configuracoes = {
            "provedor": "ollama",
            "host": os.getenv("OLLAMA_HOST"),
            "modelo": os.getenv("OLLAMA_EMBEDDING_MODEL")
        }

        if not configuracoes["host"]:
            raise ValueError("OLLAMA_HOST não configurado.")

        if not configuracoes["modelo"]:
            raise ValueError(
                "OLLAMA_EMBEDDING_MODEL não configurado."
            )

    else:
        raise ValueError(
            f"Provedor de embeddings não suportado: {provedor}"
        )

    return configuracoes


# ==================================================
# EMBEDDINGS — GEMINI
# ==================================================

def gerar_embedding_gemini(texto, tarefa, configuracoes=None):

    from google import genai
    from google.genai import types

    if configuracoes is None:
        configuracoes = carregar_configuracoes_embedding("gemini")

    cliente = genai.Client(
        api_key=configuracoes["api_key"]
    )

    resultado = cliente.models.embed_content(
        model=configuracoes["modelo"],
        contents=texto,
        config=types.EmbedContentConfig(
            task_type=tarefa
        )
    )

    vetor = resultado.embeddings[0].values

    return vetor


# ==================================================
# EMBEDDINGS — OPENAI
# ==================================================

def gerar_embedding_openai(texto, tarefa, configuracoes=None):
    from openai import OpenAI

    if configuracoes is None:
        configuracoes = carregar_configuracoes_embedding("openai")

    cliente = OpenAI(
        api_key=configuracoes["api_key"],
        timeout=60.0,
        max_retries=1
    )

    resultado = cliente.embeddings.create(
        model=configuracoes["modelo"],
        input=texto
    )

    vetor = resultado.data[0].embedding

    return vetor


# ==================================================
# EMBEDDINGS — OLLAMA
# ==================================================

def gerar_embedding_ollama(texto, tarefa, configuracoes=None):

    if configuracoes is None:
        configuracoes = carregar_configuracoes_embedding("ollama")

    host = configuracoes["host"].rstrip("/")
    url = f"{host}/api/embed"

    dados = {
        "model": configuracoes["modelo"],
        "input": texto
    }

    resposta = requests.post(
        url,
        json=dados,
        timeout=(10, 120),
        verify=True
    )

    resposta.raise_for_status()

    resultado = resposta.json()

    vetores = resultado.get("embeddings")

    if not vetores:
        raise RuntimeError(
            "O Ollama não devolveu embeddings."
        )

    return vetores[0]


# ==================================================
# SELEÇÃO DE PROVEDORES DE EMBEDDINGS
# ==================================================


def gerar_embedding_llm(texto, tarefa="RETRIEVAL_QUERY", provedor=None):
    """
    Gera embeddings através do provedor selecionado.

    Args:
        texto: Texto a transformar em vetor.
        tarefa: RETRIEVAL_DOCUMENT ou RETRIEVAL_QUERY.
        provedor: Se indicado, utiliza exclusivamente esse provedor.
                  Se omitido, respeita EMBEDDING_MODE.

    Returns:
        dict: Vetor, provedor, modelo, dimensão e tarefa.

    IMPORTANTE:
        O vetor deve ser utilizado apenas com um índice
        FAISS construído pelo mesmo modelo de embeddings.
    """

    if not isinstance(texto, str) or not texto.strip():
        raise ValueError("O texto para embedding não pode estar vazio.")

    tarefa = tarefa.strip().upper()

    tarefas_validas = { 
        "RETRIEVAL_DOCUMENT",
        "RETRIEVAL_QUERY"
    }

    if tarefa not in tarefas_validas:
        raise ValueError(
            f"Tarefa de embedding não suportada: {tarefa}"
        )

    funcoes_provedores = {
        "gemini": gerar_embedding_gemini,
        "openai": gerar_embedding_openai,
        "ollama": gerar_embedding_ollama
    }

    # Provedor indicado explicitamente: utilização exclusiva.
    if provedor is not None:

        ordem_provedores = [provedor.strip().lower()]

    else:

        modo = os.getenv(
            "EMBEDDING_MODE", "manual"
        ).strip().lower()

        if modo == "manual":

            provedor_manual = os.getenv(
                "EMBEDDING_PROVIDER", "ollama"
            ).strip().lower()

            ordem_provedores = [provedor_manual]

        elif modo == "auto":

            provedores = os.getenv(
                "EMBEDDING_FALLBACK_ORDER",
                "ollama,gemini,openai"
            )

            ordem_provedores = [
                p.strip().lower()
                for p in provedores.split(",")
                if p.strip()
            ]

        else:
            raise ValueError(
                f"Modo de embeddings não suportado: {modo}"
            )

    ordem_provedores = list(dict.fromkeys(ordem_provedores))

    erros = []

    for nome_provedor in ordem_provedores:

        funcao = funcoes_provedores.get(nome_provedor)

        if funcao is None:
            erros.append(
                f"{nome_provedor}: provedor não reconhecido."
            )
            continue

        try:
            configuracoes = carregar_configuracoes_embedding(
                nome_provedor
            )

            logger.info(
                "A tentar gerar embedding: provedor=%s, modelo=%s, tarefa=%s",
                nome_provedor,
                configuracoes["modelo"],
                tarefa
            )

            vetor = funcao(
                texto,
                tarefa,
                configuracoes
            )

            if vetor is None or len(vetor) == 0:
                raise RuntimeError(
                    "O provedor devolveu um embedding vazio."
                )

            resultado = {
                "vetor": list(vetor),
                "provedor": nome_provedor,
                "modelo": configuracoes["modelo"],
                "dimensao": len(vetor),
                "tarefa": tarefa
            }

            logger.info(
                "Embedding gerado: provedor=%s, modelo=%s, dimensão=%s",
                nome_provedor,
                configuracoes["modelo"],
                len(vetor)
            )

            return resultado

        except Exception as erro:

            erros.append(
                f"{nome_provedor}: {erro}"
            )

            logger.warning(
                "Falha na geração de embedding com %s: %s",
                nome_provedor,
                erro
            )

    raise RuntimeError(
        "Nenhum provedor de embeddings conseguiu responder.\n"
        + "\n".join(erros)
    )

