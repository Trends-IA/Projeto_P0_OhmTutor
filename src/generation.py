
import json
import re

from client import enviar_prompt_llm



def gerar_pergunta(contexto, historico=None):
    """
    Gera uma questão pedagógica socrática com base no
    material didático e no histórico de aprendizagem.
    """

    if not contexto:
        return (
            "Não foram encontrados elementos suficientes "
            "no documento para elaborar uma questão."
        )

    # 1. Organizar o contexto recuperado
    texto_contexto = ""

    for resultado in contexto:
        texto_contexto += (
            f"Página {resultado['pagina']}:\n"
            f"{resultado['texto']}\n\n"
        )

    # 2. Preparar o histórico de aprendizagem
    if historico:

        historico_texto = ""

        for interacao in historico:
            historico_texto += (
                f"Pergunta anterior: {interacao['pergunta']}\n"
                f"Resposta do estudante: {interacao['resposta']}\n"
                f"Análise: {json.dumps(interacao['analise'], ensure_ascii=False)}\n"
                f"Feedback: {interacao['feedback']}\n\n"
            )

    else:
        historico_texto = (
            "Esta é a primeira questão da sessão. "
            "Ainda não existem interações anteriores."
        )

    # 3. Construir o prompt pedagógico
    prompt = f"""
Assume o papel de um tutor virtual de Física,
especializado em Eletricidade e na abordagem socrática
da aprendizagem.

O teu objetivo é promover a compreensão conceptual,
o raciocínio científico e a aplicação dos conhecimentos
relacionados com a Lei de Ohm.

MATERIAL DIDÁTICO DE REFERÊNCIA:

{texto_contexto}

HISTÓRICO DE APRENDIZAGEM:

{historico_texto}

TAREFA:

Formula uma única questão pedagógica para o estudante,
considerando o conteúdo do material e o seu histórico
de aprendizagem.

PRINCÍPIOS PEDAGÓGICOS:

1. COMPREENSÃO CONCEPTUAL
Privilegia questões que ajudem o estudante a compreender
o significado físico dos conceitos, em vez de exigir
a simples reprodução de definições.

2. RACIOCÍNIO CIENTÍFICO
Estimula o estudante a explicar relações, interpretar
fenómenos e justificar as suas ideias.

3. CONTEXTUALIZAÇÃO
Sempre que possível, apresenta situações físicas
concretas relacionadas com circuitos elétricos.

4. PROGRESSÃO DA APRENDIZAGEM
Organiza a aprendizagem numa progressão conceptual:
- Compreensão dos conceitos fundamentais;
- Relação entre tensão, corrente e resistência;
- Interpretação de situações físicas;
- Aplicação matemática da Lei de Ohm;
- Resolução e interpretação de problemas.

Não precisas de seguir rigidamente esta sequência.
Considera os conhecimentos já demonstrados pelo estudante.

5. ABORDAGEM SOCRÁTICA
Procura estimular a reflexão do estudante.
Evita perguntas que revelem directamente a resposta.
Não transformes a questão num exercício de memorização.

6. ADEQUAÇÃO DA DIFICULDADE
Considera o histórico de aprendizagem.
Se o estudante demonstrou dificuldades, apresenta
uma questão mais simples ou explora o conceito de outra forma.
Se demonstrou domínio, aumenta gradualmente a complexidade.

7. UNIDADE DA QUESTÃO
Apresenta apenas uma pergunta de cada vez.
Evita reunir vários pedidos independentes na mesma questão,
como definição, fórmula, unidade e aplicação simultaneamente.

8. RESPEITO PELO MATERIAL
Utiliza o documento como referência científica.
Não inventes conceitos, relações ou informações que não
estejam fundamentados no material fornecido.
Não exijas que o estudante mencione tudo o que aparece
no documento.

9. LINGUAGEM
Utiliza português claro, natural e adequado a estudantes
de Física do ensino superior.
Evita expressões como:
"Segundo o texto..."
"De acordo com o documento..."
"Como o material define..."

10. CONTINUIDADE
Não repitas questões anteriores.
Considera as respostas e dificuldades já identificadas.

FORMATO DA RESPOSTA:

- Apresenta uma breve introdução conversacional, se necessário.
- Formula apenas uma questão.
- Não apresentes a resposta nem a resolução.
- Não acrescentes uma lista de outras perguntas.
- Dirige-te directamente ao estudante.

Apresenta apenas a mensagem que será enviada ao estudante.
"""

    # 4. Enviar o prompt ao provedor de LLM configurado
    resposta = enviar_prompt_llm(prompt)

    return resposta.strip()

## Análise da resposta apresentada pelo aluno

def analisar_resposta(pergunta, resposta, contexto):
    """
    Analisa a resposta do estudante considerando a pergunta,
    o material didático e os princípios de avaliação pedagógica.

    A análise serve de base à geração de feedback socrático.
    """

    # 1. Verificar a existência de contexto
    if not contexto:
        return {
            "erro": (
                "Não existem elementos suficientes no documento "
                "para avaliar a resposta."
            )
        }

    # 2. Verificar se o estudante apresentou uma resposta
    if not resposta or not resposta.strip():
        return {
            "conceitos_corretos": [],
            "erros_identificados": [],
            "lacunas": [
                "O estudante não apresentou uma resposta à questão."
            ],
            "possiveis_concecoes_alternativas": [],
            "conhecimentos_complementares": [],
            "nivel_compreensao": "Não demonstrado"
        }

    # 3. Organizar o contexto recuperado
    texto_contexto = ""

    for resultado in contexto:
        texto_contexto += (
            f"Página {resultado['pagina']}:\n"
            f"{resultado['texto']}\n\n"
        )

    # 4. Construir o prompt de análise
    prompt = f"""
Assume o papel de um especialista em ensino de Física,
com experiência em avaliação da aprendizagem e no método
socrático de orientação pedagógica.

A tua tarefa é analisar a resposta do estudante de forma
criteriosa, objetiva e individualizada.

A avaliação deve considerar prioritariamente a questão
apresentada, utilizando o material didático como referência
científica.

MATERIAL DIDÁTICO DE REFERÊNCIA:
{texto_contexto}

QUESTÃO APRESENTADA:
{pergunta}

RESPOSTA DO ESTUDANTE:
{resposta}


CRITÉRIOS DE ANÁLISE:

1. CONCEITOS CORRETOS
Identifica os conceitos, relações físicas, princípios
ou procedimentos que o estudante demonstrou compreender
corretamente.

Valoriza os conhecimentos corretos, mesmo quando
a resposta estiver incompleta.

2. ERROS IDENTIFICADOS
Identifica afirmações cientificamente incorretas,
interpretações inadequadas ou relações físicas
estabelecidas de forma errada.

Distingue erros conceptuais de imprecisões de linguagem.

Não identifiques erros sem evidências na resposta.

3. LACUNAS
Identifica informações ou explicações necessárias
para responder adequadamente à questão que não foram
apresentadas ou desenvolvidas pelo estudante.

Considera apenas omissões que comprometem a resposta
ou deixam incompleto um requisito da questão.

Não confundas respostas concisas com respostas incompletas.

4. POSSÍVEIS CONCEÇÕES ALTERNATIVAS
Identifica possíveis interpretações equivocadas
que possam estar subjacentes ao raciocínio do estudante.

Apresenta-as apenas quando existirem indícios na resposta.

Não trates hipóteses como diagnósticos definitivos.

5. CONHECIMENTOS COMPLEMENTARES
Regista conhecimentos relacionados com o tema que
poderiam aprofundar a resposta, mas que não eram
necessários para responder à questão.

Não os classifiques como erros ou lacunas.

6. NÍVEL DE COMPREENSÃO
Avalia a compreensão demonstrada especificamente
em relação à questão apresentada.

Considera:
- Compreensão suficiente: resposta correta e completa
  relativamente ao que foi solicitado.
- Compreensão parcial: demonstra conhecimentos corretos,
  mas apresenta uma lacuna relevante.
- Compreensão insuficiente: apresenta erros conceptuais
  importantes ou não consegue responder adequadamente.
- Não demonstrado: não existem elementos suficientes
  na resposta para avaliar a compreensão.

Não avalies o domínio integral do documento.
Não atribuas um nível baixo apenas porque a resposta
é breve ou utiliza linguagem simples.


REGRAS FUNDAMENTAIS DE AVALIAÇÃO:

- Avalia prioritariamente a resposta em relação à questão.
- Utiliza o material didático como referência científica.
- Não exijas informações que não foram solicitadas.
- Não penalizes a ausência de conhecimentos complementares.
- Distingue erros científicos de simples omissões.
- Considera respostas parcialmente corretas.
- Não inventes erros, lacunas ou conceções alternativas.
- Não repitas a mesma informação em diferentes categorias.
- Não confundas uma possível conceção alternativa
  com um erro comprovado.
- Se a resposta estiver correta e completa, reconhece
  esse resultado, mesmo que existam conhecimentos
  complementares por explorar.
- Se a resposta não responder à questão, identifica
  essa situação claramente.
- A análise deve ser objetiva e suficientemente concisa
  para permitir a geração de feedback pedagógico.


RELAÇÃO COM O MÉTODO SOCRÁTICO:

A análise será utilizada por outro componente do tutor
para produzir feedback socrático.

Por isso, identifica claramente a principal dificuldade
que poderá ser explorada através de uma pergunta orientadora.

Não elabores perguntas ao estudante nesta etapa.
Não apresentes feedback nesta etapa.
Limita-te à análise da resposta.


FORMATO DE SAÍDA:

Devolve exclusivamente um objeto JSON válido,
sem comentários adicionais, com a seguinte estrutura:

{{
    "conceitos_corretos": [],
    "erros_identificados": [],
    "lacunas": [],
    "possiveis_concecoes_alternativas": [],
    "conhecimentos_complementares": [],
    "nivel_compreensao": ""
}}

Os cinco primeiros campos devem ser listas de textos.
O campo nivel_compreensao deve ser uma cadeia de texto.

Não acrescentes outros campos.
Não utilizes Markdown.
"""

    # 5. Enviar o prompt ao provedor de LLM configurado
    resultado = enviar_prompt_llm(prompt)

    # 6. Interpretar e validar o JSON devolvido
    try:
        resultado_limpo = resultado.strip()

        # Remover marcadores Markdown, caso existam
        resultado_limpo = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            resultado_limpo,
            flags=re.IGNORECASE
        ).strip()

        analise = json.loads(resultado_limpo)
        analise.setdefault("possiveis_concecoes_alternativas", [])

        # Verificar se o resultado é um dicionário
        if not isinstance(analise, dict):
            raise ValueError(
                "A resposta do modelo não é um objeto JSON."
            )

        # Campos obrigatórios
        campos_obrigatorios = [
            "conceitos_corretos",
            "erros_identificados",
            "lacunas",
            "possiveis_concecoes_alternativas",
            "conhecimentos_complementares",
            "nivel_compreensao"
        ]

        # Verificar campos em falta
        for campo in campos_obrigatorios:
            if campo not in analise:
                raise ValueError(
                    f"Campo obrigatório ausente: {campo}"
                )

        # Verificar campos adicionais
        campos_adicionais = set(analise) - set(campos_obrigatorios)

        if campos_adicionais:
            raise ValueError(
                f"Campos não previstos na análise: {campos_adicionais}"
            )

        # Verificar os campos que devem ser listas
        campos_lista = [
            "conceitos_corretos",
            "erros_identificados",
            "lacunas",
            "possiveis_concecoes_alternativas",
            "conhecimentos_complementares"
        ]

        for campo in campos_lista:
            if not isinstance(analise[campo], list):
                raise ValueError(
                    f"O campo '{campo}' deve ser uma lista."
                )

            if not all(
                isinstance(item, str)
                for item in analise[campo]
            ):
                raise ValueError(
                    f"Todos os elementos de '{campo}' devem ser textos."
                )

        # Verificar o nível de compreensão
        if not isinstance(analise["nivel_compreensao"], str):
            raise ValueError(
                "O nível de compreensão deve ser um texto."
            )

        return analise

    except (json.JSONDecodeError, ValueError) as erro:
        raise ValueError(
            "Não foi possível interpretar ou validar "
            f"a análise devolvida pelo modelo: {erro}"
        ) from erro


# Resposta do Tutor

def gerar_feedback(analise):
    """
    Produz feedback pedagógico socrático, individualizado
    e conciso, com base na análise da resposta do estudante.

    A análise pedagógica é utilizada exclusivamente
    pelo tutor e não deve ser apresentada ao estudante.
    """

    if not analise:
        return (
            "Não foi possível analisar a tua resposta. "
            "Vamos tentar novamente."
        )

    if "erro" in analise:
        return analise["erro"]

    # 1. Extrair os elementos da análise
    conceitos_corretos = analise.get(
        "conceitos_corretos", []
    )

    erros_identificados = analise.get(
        "erros_identificados", []
    )

    lacunas = analise.get(
        "lacunas", []
    )

    concecoes = analise.get(
        "possiveis_concecoes_alternativas", []
    )

    conhecimentos_complementares = analise.get(
        "conhecimentos_complementares", []
    )

    nivel_compreensao = analise.get(
        "nivel_compreensao", "Não identificado"
    )

    # 2. Construir o prompt pedagógico
    prompt = f"""
Assume o papel de um tutor virtual de Física,
especializado no ensino de Eletricidade.

A tua abordagem pedagógica deve basear-se no
MÉTODO SOCRÁTICO, orientando o estudante através
da reflexão, de pistas e de perguntas orientadoras.

O objetivo é promover a construção progressiva
do conhecimento, respeitando o raciocínio e os
conhecimentos já demonstrados pelo estudante.

ANÁLISE PEDAGÓGICA INTERNA:

CONCEITOS CORRETOS:
{json.dumps(conceitos_corretos, ensure_ascii=False, indent=4)}

ERROS IDENTIFICADOS:
{json.dumps(erros_identificados, ensure_ascii=False, indent=4)}

LACUNAS IDENTIFICADAS:
{json.dumps(lacunas, ensure_ascii=False, indent=4)}

POSSÍVEIS CONCEÇÕES ALTERNATIVAS:
{json.dumps(concecoes, ensure_ascii=False, indent=4)}

CONHECIMENTOS COMPLEMENTARES:
{json.dumps(conhecimentos_complementares, ensure_ascii=False, indent=4)}

NÍVEL DE COMPREENSÃO:
{nivel_compreensao}


PRINCÍPIOS PEDAGÓGICOS:

1. RECONHECIMENTO DA APRENDIZAGEM
- Começa por reconhecer o que o estudante compreendeu.
- Valoriza os conceitos corretos, mesmo numa resposta parcial.
- Evita elogios genéricos ou exagerados.

2. RESPEITO PELA RESPOSTA
- Baseia o feedback exclusivamente na análise apresentada.
- Não inventes conhecimentos, erros ou dificuldades.
- Relaciona o feedback diretamente com a questão apresentada.

3. RESPOSTAS PARCIAIS
- Reconhece o conhecimento demonstrado.
- Identifica apenas a principal dificuldade.
- Utiliza uma pista ou pergunta orientadora para estimular
  a reflexão.
- Não apresentes imediatamente a resposta completa.

4. TRATAMENTO DE ERROS
- Ajuda o estudante a reconsiderar o raciocínio.
- Explica brevemente o problema identificado, quando necessário.
- Privilegia perguntas que conduzam à descoberta.
- Evita linguagem punitiva ou desmotivadora.

5. TRATAMENTO DE LACUNAS
- Considera apenas lacunas relevantes para a questão.
- Não exijas informações que não foram solicitadas.
- Não confundas ausência de conhecimentos complementares
  com falta de compreensão.

6. MÉTODO SOCRÁTICO
- Estimula o raciocínio através de perguntas orientadoras.
- Apresenta, no máximo, uma pergunta de cada vez.
- Foca a pergunta na principal dificuldade identificada.
- Não reveles diretamente a resposta que o estudante
  precisa de descobrir.
- Não faças perguntas quando a resposta já demonstrar
  compreensão suficiente.

7. RESPOSTAS CORRETAS
- Reconhece explicitamente a compreensão demonstrada.
- Reforça brevemente o conceito fundamental.
- Não introduzas dificuldades artificiais.
- Não prolongues desnecessariamente a interação.

8. CONHECIMENTOS COMPLEMENTARES
- Utiliza-os apenas quando forem relevantes para
  aprofundar a aprendizagem.
- Nunca os apresentes como erros ou lacunas.
- Não introduzas novos conteúdos sem necessidade.

9. CONTINUIDADE DA APRENDIZAGEM
- Ajuda o estudante a resolver a dificuldade em discussão.
- Não avances automaticamente para uma nova matéria.
- Mantém uma orientação pedagógica coerente.


LIMITAÇÃO DO NÚMERO DE PALAVRAS:

- Reconhecimento inicial: máximo de 15 palavras.
- Feedback completo: preferencialmente entre 30 e 60 palavras.
- Pergunta orientadora: máximo de 25 palavras.
- Limite absoluto da mensagem: 80 palavras.

A concisão é obrigatória. Evita repetições,
explicações desnecessárias e informações secundárias.


ESTRUTURA DO FEEDBACK:

Organiza a mensagem naturalmente, de acordo com
a resposta do estudante:

1. Reconhecimento do conhecimento demonstrado.
2. Orientação sobre a principal dificuldade, se existir.
3. Uma pergunta socrática, quando necessária.
4. Breve incentivo à aprendizagem, se apropriado.

Não precisas de utilizar todos os elementos em
todas as respostas.


REGRAS FINAIS:

- Utiliza português claro e natural.
- Dirige-te diretamente ao estudante.
- Não apresentes a análise pedagógica.
- Não apresentes JSON.
- Não reveles informações sobre os critérios internos
  de avaliação.
- Não atribuas notas ou classificações.
- Não apresentes listas extensas.
- Não apresentes várias perguntas.
- Não ultrapasses 80 palavras.
- Não reveles automaticamente a resposta completa.

IMPORTANTE:
A análise pedagógica é informação interna do tutor.
O estudante deve receber apenas uma mensagem natural,
conversacional, acolhedora e pedagogicamente orientadora.

Produz exclusivamente o feedback dirigido ao estudante.
"""

    # 3. Enviar o prompt ao provedor de LLM configurado
    resposta = enviar_prompt_llm(prompt)

    return resposta.strip()
