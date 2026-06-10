// DOM Element References
const onboardingModal = document.getElementById("onboardingModal");
const onboardingForm = document.getElementById("onboardingForm");
const onboardingError = document.getElementById("onboardingError");

const profileName = document.getElementById("profileName");
const profileEmail = document.getElementById("profileEmail");
const profileLocation = document.getElementById("profileLocation");
const btnResetSession = document.getElementById("btnResetSession");

const chatBox = document.getElementById("chatBox");
const chatForm = document.getElementById("chatForm");
const userInput = document.getElementById("userInput");
const btnSend = document.getElementById("btnSend");
const typingIndicator = document.getElementById("typingIndicator");
const shortcutButtons = document.querySelectorAll(".btn-shortcut");

// Application State Variables
let userId = localStorage.getItem("chatbot_user_id") || null;
let userName = localStorage.getItem("chatbot_user_name") || null;
let userEmail = localStorage.getItem("chatbot_user_email") || null;
let userLocation = localStorage.getItem("chatbot_user_location") || null;

// Initialize Application
document.addEventListener("DOMContentLoaded", () => {
    if (userId) {
        // User already onboarded: load dashboard and greet
        hideOnboardingModal();
        populateSidebarProfile();
        greetUser(userName);
    } else {
        // Show registration onboarding form
        showOnboardingModal();
    }
});

// Reset Session / Log Out
btnResetSession.addEventListener("click", () => {
    localStorage.clear();
    userId = null;
    userName = null;
    userEmail = null;
    userLocation = null;
    chatBox.innerHTML = "";
    showOnboardingModal();
});

// Onboarding Form Handler
onboardingForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    onboardingError.classList.add("hidden");
    onboardingError.textContent = "";

    const name = document.getElementById("regName").value.trim();
    const email = document.getElementById("regEmail").value.trim();
    const phone = document.getElementById("regPhone").value.trim();
    const location = document.getElementById("regLocation").value.trim();

    try {
        const response = await fetch("/register-user", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ name, email, phone, location })
        });

        const data = await response.json();

        if (response.ok && data.success) {
            // Cache credentials in browser storage
            userId = data.user_id;
            userName = data.name;
            userEmail = email;
            userLocation = location;

            localStorage.setItem("chatbot_user_id", userId);
            localStorage.setItem("chatbot_user_name", userName);
            localStorage.setItem("chatbot_user_email", userEmail);
            localStorage.setItem("chatbot_user_location", userLocation);

            hideOnboardingModal();
            populateSidebarProfile();
            greetUser(userName);
        } else {
            const errorMsg = data.errors ? data.errors.join(" ") : (data.error || "Failed to register. Please try again.");
            showRegistrationError(errorMsg);
        }
    } catch (err) {
        console.error("Registration request failed:", err);
        showRegistrationError("Could not connect to the server. Please check if the backend is running.");
    }
});

// Chat Form Submission
chatForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const message = userInput.value.trim();
    if (!message) return;

    await handleUserMessage(message);
});

// Sidebar Quick Action FAQ Button click handlers
shortcutButtons.forEach(btn => {
    btn.addEventListener("click", async () => {
        const message = btn.getAttribute("data-message");
        if (message) {
            await handleUserMessage(message);
        }
    });
});

// Send message routine
async function handleUserMessage(message) {
    if (!userId) {
        showOnboardingModal();
        return;
    }

    // Append user message immediately
    appendMessage(message, "user");
    userInput.value = "";
    userInput.focus();

    // Show typing state
    showTypingIndicator();
    disableInput();

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ user_id: userId, message: message })
        });

        const data = await response.json();

        // Introduce simulated latency for a natural conversation pace (e.g. 700ms)
        await new Promise(resolve => setTimeout(resolve, 700));

        hideTypingIndicator();
        enableInput();

        if (response.ok && data.success) {
            appendMessage(data.response, "bot");
        } else {
            appendMessage(data.error || "Sorry, I am having trouble understanding you right now.", "bot");
        }
    } catch (err) {
        console.error("Chat message delivery failed:", err);
        await new Promise(resolve => setTimeout(resolve, 500));
        hideTypingIndicator();
        enableInput();
        appendMessage("Connection lost. Please verify your internet connection or check if the server is offline.", "bot");
    }
}

// UI Rendering Helpers
function appendMessage(text, sender) {
    const messageDiv = document.createElement("div");
    messageDiv.className = `message ${sender}-message`;

    // Sanitize and format basic markdown (**bold** and \n)
    const formattedText = parseMarkdown(text);
    
    // Embed content and timestamp
    messageDiv.innerHTML = `
        <div class="message-content">${formattedText}</div>
        <span class="message-time">${getCurrentTime()}</span>
    `;

    chatBox.appendChild(messageDiv);
    scrollToBottom();
}

function greetUser(name) {
    // Initial friendly greeting
    appendMessage(`Hello **${name}**! How can I help you today? You can query order updates, ask FAQ details, report complaints, or request to talk to a human agent.`, "bot");
}

function parseMarkdown(text) {
    // Escape HTML entities to prevent XSS vulnerability
    let safe = text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");

    // Convert **bold text** to strong elements
    safe = safe.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");

    // Convert newline breaks into standard line breaks
    safe = safe.replace(/\n/g, "<br>");

    return safe;
}

function getCurrentTime() {
    const now = new Date();
    let hours = now.getHours();
    let minutes = now.getMinutes();
    const ampm = hours >= 12 ? 'PM' : 'AM';
    
    hours = hours % 12;
    hours = hours ? hours : 12; // convert 0 to 12
    minutes = minutes < 10 ? '0' + minutes : minutes;
    
    return `${hours}:${minutes} ${ampm}`;
}

function scrollToBottom() {
    chatBox.scrollTop = chatBox.scrollHeight;
}

// Modal Toggle Helpers
function showOnboardingModal() {
    onboardingModal.classList.remove("hidden");
    document.getElementById("regName").focus();
}

function hideOnboardingModal() {
    onboardingModal.classList.add("hidden");
}

function showRegistrationError(msg) {
    onboardingError.textContent = msg;
    onboardingError.classList.remove("hidden");
}

function populateSidebarProfile() {
    profileName.textContent = userName || "N/A";
    profileEmail.textContent = userEmail || "N/A";
    profileLocation.textContent = userLocation || "N/A";
}

// Input Control Helpers
function disableInput() {
    userInput.disabled = true;
    btnSend.disabled = true;
}

function enableInput() {
    userInput.disabled = false;
    btnSend.disabled = false;
    userInput.focus();
}

function showTypingIndicator() {
    typingIndicator.classList.remove("hidden");
    scrollToBottom();
}

function hideTypingIndicator() {
    typingIndicator.classList.add("hidden");
}
