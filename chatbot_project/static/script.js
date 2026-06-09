const chatForm = document.getElementById("chatForm");
const userInput = document.getElementById("userInput");
const chatBox = document.getElementById("chatBox");

function appendMessage(text, sender, extraClass = "") {
    const message = document.createElement("div");
    message.className = `message ${sender}-message ${extraClass}`.trim();
    message.textContent = text;
    chatBox.appendChild(message);
    chatBox.scrollTop = chatBox.scrollHeight;
    return message;
}

async function sendMessage(message) {
    const response = await fetch("/chat", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ message }),
    });

    if (!response.ok) {
        throw new Error("Request failed");
    }

    return response.json();
}

chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const message = userInput.value.trim();
    if (!message) {
        return;
    }

    appendMessage(message, "user");
    userInput.value = "";
    userInput.focus();

    const typingMessage = appendMessage("Typing...", "bot", "typing-message");
    const sendButton = chatForm.querySelector("button");
    sendButton.disabled = true;

    try {
        const data = await sendMessage(message);
        typingMessage.remove();
        appendMessage(data.response || "Sorry, I didn't understand. Can you rephrase?", "bot");
    } catch (error) {
        typingMessage.remove();
        appendMessage("Sorry, I couldn't connect to support. Please try again.", "bot");
    } finally {
        sendButton.disabled = false;
    }
});
