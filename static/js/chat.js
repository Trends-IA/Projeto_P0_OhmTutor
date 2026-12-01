
// 1. ELEMENTOS DA INTERFACE
const chatMessages = document.getElementById("chat-messages");
const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");
const sendButton = document.getElementById("send-button");

// 2. ACTIVAR E DESACTIVAR A ENTRADA
function ativarEntrada() {
    messageInput.disabled = false;
    sendButton.disabled = false;
    messageInput.focus();
}

function desativarEntrada() {
    messageInput.disabled = true;
    sendButton.disabled = true;
}

// 3. ROLAR A CONVERSA PARA BAIXO
function rolarParaFim() {
    const painel = document.querySelector(".conversation-panel");

    painel.scrollTo({
        top: painel.scrollHeight,
        behavior: "smooth"
    });
}

// 4. CRIAR UMA MENSAGEM
function criarMensagem(tipo) {
    const mensagem = document.createElement("div");
    mensagem.classList.add("message");

    if (tipo === "tutor") {
        mensagem.classList.add("tutor-message");
    } else {
        mensagem.classList.add("student-message");
    }

    const identificacao = document.createElement("span");
    identificacao.classList.add("message-label");
    identificacao.textContent =
        tipo === "tutor" ? "OhmTutor" : "Estudante";

    const conteudo = document.createElement("div");
    conteudo.classList.add("message-content");

    mensagem.appendChild(identificacao);
    mensagem.appendChild(conteudo);

    chatMessages.appendChild(mensagem);

    return conteudo;
}

// 5. MOSTRAR MENSAGEM DO ESTUDANTE
function adicionarMensagemEstudante(texto) {
    const conteudo = criarMensagem("estudante");
    conteudo.textContent = texto;
    rolarParaFim();
}

// 6. MOSTRAR MENSAGEM DO TUTOR COM EFEITO DE ESCRITA
function escreverMensagemTutor(texto, velocidade = 20) {
    return new Promise((resolve) => {
        const conteudo = criarMensagem("tutor");
        let indice = 0;

        function escreverCaracter() {
            if (indice < texto.length) {
                conteudo.textContent += texto.charAt(indice);
                indice++;

                rolarParaFim();
                setTimeout(escreverCaracter, velocidade);
            } else {
                resolve();
            }
        }

        escreverCaracter();
    });
}

// 7. INDICADOR DE DIGITAÇÃO
function mostrarDigitando() {
    const indicador = document.createElement("div");

    indicador.classList.add(
        "message",
        "tutor-message",
        "typing-indicator"
    );

    indicador.id = "typing-indicator";
    indicador.textContent = "OhmTutor está a escrever...";

    chatMessages.appendChild(indicador);
    rolarParaFim();
}

function removerDigitando() {
    const indicador = document.getElementById("typing-indicator");

    if (indicador) {
        indicador.remove();
    }
}

// 8. LIMPAR CAMPO DE ENTRADA
function limparEntrada() {
    messageInput.value = "";
    messageInput.style.height = "auto";
}

// 9. AJUSTAR ALTURA DO CAMPO
messageInput.addEventListener("input", () => {
    messageInput.style.height = "auto";

    messageInput.style.height =
        Math.min(messageInput.scrollHeight, 130) + "px";
});

// 10. OBTER MENSAGEM DO ESTUDANTE
function obterMensagemEstudante() {
    const texto = messageInput.value.trim();

    if (!texto) {
        return null;
    }

    return texto;
}

// 11. APRESENTAR MENSAGENS RECEBIDAS DO FLASK
async function apresentarMensagens(mensagens) {
    for (const mensagem of mensagens || []) {
        await escreverMensagemTutor(mensagem.texto);
    }
}

// 12. INICIAR CONVERSA
async function iniciarConversa() {
    desativarEntrada();

    try {
        const resposta = await fetch("/api/iniciar");
        const dados = await resposta.json();

        if (!resposta.ok) {
            throw new Error(dados.erro || "Não foi possível iniciar.");
        }

        await apresentarMensagens(dados.mensagens);

        if (dados.input_enabled) {
            ativarEntrada();
        }

    } catch (erro) {
        console.error("Erro ao iniciar conversa:", erro);
        await escreverMensagemTutor(
            "Não foi possível iniciar a conversa. Verifica se o servidor Flask está em execução."
        );
    }
}

// 13. ENVIAR MENSAGEM AO FLASK
async function enviarMensagem(texto) {
    desativarEntrada();
    mostrarDigitando();

    try {
        const resposta = await fetch("/api/mensagem", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                mensagem: texto
            })
        });

        const dados = await resposta.json();

        removerDigitando();

        if (!resposta.ok) {
            throw new Error(dados.erro || "Erro ao processar mensagem.");
        }

        await apresentarMensagens(dados.mensagens);

        if (dados.restart) {
            adicionarBotaoReiniciar();
        } else if (dados.input_enabled) {
            ativarEntrada();
        }

    } catch (erro) {
        removerDigitando();

        console.error("Erro ao enviar mensagem:", erro);

        await escreverMensagemTutor(
            erro.message || "Ocorreu um problema ao processar a tua mensagem. Tenta novamente."
        );

        ativarEntrada();
    }
}

// 14. BOTÃO PARA REINICIAR A CONVERSA
function adicionarBotaoReiniciar() {
    if (document.getElementById("restart-button")) {
        return;
    }

    const botao = document.createElement("button");

    botao.id = "restart-button";
    botao.textContent = "Iniciar nova sessão";
    botao.classList.add("restart-button");

    botao.addEventListener("click", async () => {
        chatMessages.innerHTML = "";
        botao.remove();
        await iniciarConversa();
    });

    chatMessages.appendChild(botao);
    rolarParaFim();
}

// 15. EVENTO DE ENVIO DO FORMULÁRIO
chatForm.addEventListener("submit", async (evento) => {
    evento.preventDefault();

    const texto = obterMensagemEstudante();

    if (!texto) {
        return; 
    }

    adicionarMensagemEstudante(texto);
    limparEntrada();

    await enviarMensagem(texto);
});

// 16. INICIAR AUTOMATICAMENTE QUANDO A PÁGINA ABRIR
document.addEventListener("DOMContentLoaded", iniciarConversa);
