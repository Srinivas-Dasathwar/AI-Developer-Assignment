
const API_URL = "http://127.0.0.1:8000";

let chatHistory = [];
let currentChatId = null;

const fileInput = document.getElementById("fileInput");
const questionInput = document.getElementById("questionInput");
const chatMessages = document.getElementById("chatMessages");
const welcomeScreen = document.getElementById("welcomeScreen");
const documentList = document.getElementById("documentList");
const uploadStatus = document.getElementById("uploadStatus");
const uploadButton = document.getElementById("uploadButton");
const sendButton = document.getElementById("sendButton");
const chatList = document.getElementById("chatList");
const activeChatTitle = document.getElementById("activeChatTitle");

// API helper
async function apiRequest(url, options = {}) {
    const response = await fetch(`${API_URL}${url}`, options);
    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Request failed.");
    }

    return data;
}

// Display a chat message
function addMessage(message, type) {
    const messageElement = document.createElement("div");
    messageElement.className = type;
    messageElement.textContent = message;

    chatMessages.appendChild(messageElement);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    return messageElement;
}

// Show or hide welcome screen
function updateWelcomeScreen() {
    welcomeScreen.style.display =
        chatMessages.children.length === 0 ? "block" : "none";
}

// Create a new chat
async function createNewChat() {
    try {
        const chat = await apiRequest("/chats", {
            method: "POST"
        });

        currentChatId = chat.id;
        localStorage.setItem("currentChatId", currentChatId);

        chatHistory = [];
        chatMessages.innerHTML = "";
        questionInput.value = "";
        uploadStatus.textContent = "";
        fileInput.value = "";

        activeChatTitle.textContent = chat.title;
        updateWelcomeScreen();

        await loadDocuments();
        await loadChatList();

        questionInput.focus();

    } catch (error) {
        alert("Unable to create chat: " + error.message);
    }
}

// Load all chat history
async function loadChatList() {
    try {
        const data = await apiRequest("/chats");

        chatList.innerHTML = "";

        if (!data.chats || data.chats.length === 0) {
            chatList.innerHTML =
                '<p class="empty-history">No conversations yet.</p>';
            return;
        }

        data.chats.forEach(chat => {
            const item = document.createElement("div");
            item.className = "chat-item";

            if (chat.id === currentChatId) {
                item.classList.add("active");
            }

            const title = document.createElement("span");
            title.className = "chat-item-title";
            title.textContent = chat.title;

            const deleteButton = document.createElement("button");
            deleteButton.className = "delete-chat-button";
            deleteButton.textContent = "×";
            deleteButton.title = "Delete chat";

            deleteButton.addEventListener("click", event => {
                event.stopPropagation();
                deleteChat(chat.id);
            });

            item.appendChild(title);
            item.appendChild(deleteButton);

            item.addEventListener("click", () => {
                openChat(chat.id);
            });

            chatList.appendChild(item);
        });

    } catch (error) {
        chatList.innerHTML =
            '<p class="empty-history">Unable to load chat history.</p>';
        console.error(error);
    }
}

// Open an existing chat
async function openChat(chatId) {
    try {
        const data = await apiRequest(`/chats/${encodeURIComponent(chatId)}`);

        currentChatId = chatId;
        localStorage.setItem("currentChatId", currentChatId);

        chatHistory = data.messages || [];
        chatMessages.innerHTML = "";

        activeChatTitle.textContent = data.chat.title;

        chatHistory.forEach(message => {
            addMessage(
                message.content,
                message.role === "user" ? "user-message" : "bot-message"
            );
        });

        updateWelcomeScreen();

        uploadStatus.textContent = "";
        fileInput.value = "";

        await loadDocuments();
        await loadChatList();

    } catch (error) {
        alert("Unable to open chat: " + error.message);
    }
}

// Delete an entire chat
async function deleteChat(chatId) {
    const confirmed = confirm(
        "Are you sure you want to delete this conversation and its documents?"
    );

    if (!confirmed) {
        return;
    }

    try {
        await apiRequest(`/chats/${encodeURIComponent(chatId)}`, {
            method: "DELETE"
        });

        if (currentChatId === chatId) {
            currentChatId = null;
            localStorage.removeItem("currentChatId");

            chatHistory = [];
            chatMessages.innerHTML = "";
            uploadStatus.textContent = "";
            updateWelcomeScreen();
        }

        await loadChatList();

        if (!currentChatId) {
            await createNewChat();
        } else {
            await loadDocuments();
        }

    } catch (error) {
        alert("Unable to delete chat: " + error.message);
    }
}

// Upload PDF document
async function uploadDocument() {
    const file = fileInput.files[0];

    if (!file) return;

    if (!currentChatId) {
        uploadStatus.textContent = "Please create a new chat first.";
        fileInput.value = "";
        return;
    }

    if (!file.name.toLowerCase().endsWith(".pdf")) {
        uploadStatus.textContent = "Only PDF files are allowed.";
        fileInput.value = "";
        return;
    }

    const formData = new FormData();
    formData.append("file", file);
    formData.append("chat_id", currentChatId);

    uploadButton.disabled = true;
    uploadStatus.textContent = "Uploading and processing PDF...";

    try {
        const data = await apiRequest("/upload", {
            method: "POST",
            body: formData
        });

        uploadStatus.textContent =
            `${data.filename} uploaded successfully.`;

        await loadDocuments();

    } catch (error) {
        uploadStatus.textContent = "Error: " + error.message;

    } finally {
        uploadButton.disabled = false;
        fileInput.value = "";
    }
}

// Ask questions using RAG
async function sendQuestion() {
    const question = questionInput.value.trim();

    if (!question) return;

    if (!currentChatId) {
        alert("Please create a new chat first.");
        return;
    }

    hideWelcomeScreen();

    addMessage(question, "user-message");

    chatHistory.push({
        role: "user",
        content: question
    });

    questionInput.value = "";
    questionInput.style.height = "auto";

    sendButton.disabled = true;
    sendButton.textContent = "Wait...";

    const loadingMessage = addMessage("Thinking...", "bot-message");

    try {
        const data = await apiRequest("/ask", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                chat_id: currentChatId,
                question: question
            })
        });

        loadingMessage.textContent = data.answer;

        chatHistory.push({
            role: "assistant",
            content: data.answer
        });

        await loadChatList();

    } catch (error) {
        loadingMessage.textContent = "Error: " + error.message;

    } finally {
        sendButton.disabled = false;
        sendButton.textContent = "Send";
        questionInput.focus();

        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
}

// Load documents belonging to the active chat
async function loadDocuments() {
    documentList.innerHTML =
        '<p class="empty-documents">Loading documents...</p>';

    if (!currentChatId) {
        documentList.innerHTML =
            '<p class="empty-documents">No documents uploaded yet.</p>';
        return;
    }

    try {
        const data = await apiRequest(
            `/documents?chat_id=${encodeURIComponent(currentChatId)}`
        );

        documentList.innerHTML = "";

        if (!data.documents || data.documents.length === 0) {
            documentList.innerHTML =
                '<p class="empty-documents">No documents uploaded yet.</p>';
            return;
        }

        data.documents.forEach(doc => {
            const item = document.createElement("div");
            item.className = "document-item";

            const name = document.createElement("span");
            name.textContent = `📄 ${doc.filename}`;

            const deleteButton = document.createElement("button");
            deleteButton.className = "delete-document-button";
            deleteButton.textContent = "Delete";

            deleteButton.addEventListener("click", () => {
                deleteDocument(doc.filename);
            });

            item.appendChild(name);
            item.appendChild(deleteButton);

            documentList.appendChild(item);
        });

    } catch (error) {
        documentList.innerHTML = "";

        const errorElement = document.createElement("p");
        errorElement.className = "empty-documents";
        errorElement.textContent = "Error: " + error.message;

        documentList.appendChild(errorElement);
    }
}

// Delete an individual PDF
async function deleteDocument(filename) {
    const confirmed = confirm(
        `Are you sure you want to delete "${filename}"?`
    );

    if (!confirmed) return;

    try {
        const data = await apiRequest(
            `/documents/${encodeURIComponent(filename)}?chat_id=${encodeURIComponent(currentChatId)}`,
            {
                method: "DELETE"
            }
        );

        uploadStatus.textContent = data.message;

        await loadDocuments();

    } catch (error) {
        uploadStatus.textContent = "Error: " + error.message;
    }
}

// Hide welcome screen
function hideWelcomeScreen() {
    welcomeScreen.style.display = "none";
}

// Use suggested questions
function useSuggestion(question) {
    questionInput.value = question;
    questionInput.focus();
}

// Clear current conversation display
function clearChat() {
    chatHistory = [];
    chatMessages.innerHTML = "";
    updateWelcomeScreen();
}

// Initialize application
async function initializeApp() {
    await loadChatList();

    const savedChatId = localStorage.getItem("currentChatId");

    if (savedChatId) {
        try {
            await openChat(savedChatId);
            return;
        } catch (error) {
            localStorage.removeItem("currentChatId");
        }
    }

    await createNewChat();
}

// Event listeners
fileInput.addEventListener("change", uploadDocument);

questionInput.addEventListener("keydown", function(event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendQuestion();
    }
});

questionInput.addEventListener("input", function() {
    this.style.height = "auto";
    this.style.height = Math.min(this.scrollHeight, 120) + "px";
});

window.addEventListener("DOMContentLoaded", initializeApp);
