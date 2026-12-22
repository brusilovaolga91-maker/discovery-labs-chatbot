const messages = document.getElementById("messages");
const form = document.getElementById("form");
const input = document.getElementById("text");
const send = form.querySelector("button");
const status = document.getElementById("chat-status");

function addMessage(content, sender) {
    const message = document.createElement("div");
    message.className = "msg " + sender;
    message.textContent = content;
    messages.appendChild(message);
    messages.scrollTop = messages.scrollHeight;
}

async function loadBot() {
    const python = await loadPyodide();
    await python.loadPackage(["nltk", "scikit-learn"]);
    await Promise.all(["bot.py", "knowledge.json"].map(async (filename) => {
        const response = await fetch("./" + filename);
        if (!response.ok) throw new Error("Cannot load " + filename);
        python.FS.writeFile(filename, new Uint8Array(await response.arrayBuffer()));
    }));
    return python.runPython("from bot import ChatBot\nChatBot().reply");
}

async function startChat() {
    try {
        const reply = await loadBot();
        form.addEventListener("submit", (event) => {
            event.preventDefault();
            const message = input.value.trim();
            if (!message) return;
            addMessage(message, "user");
            input.value = "";
            try {
                addMessage(reply(message), "bot");
            } catch (error) {
                addMessage("Не удалось ответить. Попробуйте ещё раз.", "bot");
                console.error(error);
            }
        });
        input.disabled = false;
        send.disabled = false;
        status.hidden = true;
    } catch (error) {
        status.textContent = "Не удалось загрузить бота. Обновите страницу, чтобы повторить.";
        console.error(error);
    }
}

startChat();
