let API_URL = (
    localStorage.getItem("chat_api_url") ||
    "http://127.0.0.1:8000"
).replace(/\/+$/, "");

const apiUrlInput = document.getElementById("apiUrlInput");
const saveApiUrlButton = document.getElementById("saveApiUrl");

apiUrlInput.value = API_URL;

saveApiUrlButton.addEventListener("click", async () => {
    const newUrl = apiUrlInput.value.trim().replace(/\/+$/, "");

    if (!newUrl.startsWith("http://") &&
        !newUrl.startsWith("https://")) {
        alert("Enter a valid API URL starting with http:// or https://");
        return;
    }

    API_URL = newUrl;
    localStorage.setItem("chat_api_url", API_URL);

    await checkHealth();
    await loadHistory();

    alert("API URL saved successfully!");
});

const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const chatMessages = document.getElementById("chatMessages");
const sendButton = document.getElementById("sendButton");
const statusText = document.getElementById("status");
const newChatButton = document.getElementById("newChat");

let sessionId = localStorage.getItem("chat_session_id");

function createSession() {
    sessionId = crypto.randomUUID();
    localStorage.setItem("chat_session_id", sessionId);
}

function showWelcome(message = "Hello! How can I help you?") {
    chatMessages.innerHTML = "";

    const welcome = document.createElement("div");
    welcome.className = "welcome";

    const heading = document.createElement("h2");
    heading.textContent = message;

    welcome.appendChild(heading);
    chatMessages.appendChild(welcome);
}

function addMessage(message, role) {
    const welcome = document.querySelector(".welcome");
    if (welcome) welcome.remove();

    const element = document.createElement("div");
    element.className = `message ${role}`;
    element.textContent = message;

    chatMessages.appendChild(element);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    return element;
}

// Load saved conversation from SQLite
async function loadHistory() {
    if (!sessionId) {
        showWelcome();
        return;
    }

    try {
        const response = await fetch(
            `${API_URL}/chat/history/${encodeURIComponent(sessionId)}`
        );

        if (!response.ok) {
            throw new Error("Unable to load chat history");
        }

        const data = await response.json();

        chatMessages.innerHTML = "";

        if (!data.history || data.history.length === 0) {
            showWelcome();
            return;
        }

        data.history.forEach((item) => {
            addMessage(item.content, item.role);
        });

    } catch (error) {
        showWelcome("Could not load previous messages.");
        console.error(error);
    }
}

// Check backend connection
async function checkHealth() {
    try {
        const response = await fetch(`${API_URL}/health`);

        if (!response.ok) {
            throw new Error("Backend unavailable");
        }

        statusText.textContent = "Online";

    } catch (error) {
        statusText.textContent = "Offline";
    }
}

// Send a new message
chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const message = messageInput.value.trim();

    if (!message) return;

    if (!sessionId) createSession();

    addMessage(message, "user");
    messageInput.value = "";

    sendButton.disabled = true;
    sendButton.textContent = "Sending...";

    const loading = addMessage("Thinking...", "assistant loading");

    try {
        const response = await fetch(`${API_URL}/chat`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message,
                session_id: sessionId
            })
        });

        if (!response.ok) {
            throw new Error("Server error");
        }

        const data = await response.json();

        if (data.success === false) {
            throw new Error(data.message || "Request failed");
        }

        loading.classList.remove("loading");
        loading.textContent = data.message;

    } catch (error) {
        loading.textContent = "Unable to get a response. Please try again.";
        console.error(error);

    } finally {
        sendButton.disabled = false;
        sendButton.textContent = "Send";
        messageInput.focus();
    }
});

// Start a new conversation
newChatButton.addEventListener("click", () => {
    createSession();
    showWelcome("New conversation. Ask me anything!");
});

// Initialize application
checkHealth();
loadHistory();
setInterval(checkHealth, 10000);
