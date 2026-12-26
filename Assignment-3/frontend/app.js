
const chatBox = document.getElementById("chatBox");

function showToast(message, type = "success") {
    const container = document.getElementById("toastContainer");
    const toast = document.createElement("div");

    toast.className = `toast ${type}`;
    toast.textContent = message;

    container.appendChild(toast);

    setTimeout(() => {
        toast.classList.add("show");
    }, 10);

    setTimeout(() => {
        toast.classList.remove("show");
        setTimeout(() => toast.remove(), 300);
    }, 3500);
}


// Check server status
async function checkServer() {
    const status = document.getElementById("status");
    const statusDot = document.querySelector(".status-dot");

    try {
        const response = await fetch("/health");

        if (!response.ok) {
            throw new Error("Server unavailable");
        }

        status.textContent = "Server Connected";
        statusDot.style.background = "#22c55e";

    } catch (error) {
        status.textContent = "Server Disconnected";
        statusDot.style.background = "#ef4444";
    }
}


// Upload document
async function uploadDocument() {
    const fileInput = document.getElementById("fileInput");
    const uploadStatus = document.getElementById("uploadStatus");
    const uploadBtn = document.getElementById("uploadBtn");

    const file = fileInput.files[0];

    if (!file) {
        uploadStatus.textContent = "Please select a PDF or TXT file.";
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    uploadBtn.disabled = true;
    uploadStatus.textContent = "Uploading document...";

    try {
        const response = await fetch("/upload", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Upload failed");
        }

        uploadStatus.textContent =
            `${file.name} uploaded successfully!`;

        showToast(
            `Document uploaded successfully! ${data.chunks_created} chunks created.`,
            "success"
        );

        fileInput.value = "";

        // Refresh document list
        await loadDocuments();

    } catch (error) {
        uploadStatus.textContent = "Error: " + error.message;
        showToast(error.message, "error");

    } finally {
        uploadBtn.disabled = false;
    }
}


// Add user message
function addMessage(message, className) {
    const div = document.createElement("div");
    div.className = className;
    div.textContent = message;

    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;

    return div;
}


// Add bot message
function addBotMessage(message, isLoading = false) {
    const wrapper = document.createElement("div");
    wrapper.className = "bot-message";

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = "AI";

    const content = document.createElement("div");
    content.className = "message-content";

    const label = document.createElement("span");
    label.className = "message-label";
    label.textContent = "AI Assistant";

    const paragraph = document.createElement("p");

    if (isLoading) {
        paragraph.className = "loading-dots";
        paragraph.innerHTML = "<span></span><span></span><span></span>";
    } else {
        paragraph.textContent = message;
    }

    content.appendChild(label);
    content.appendChild(paragraph);

    wrapper.appendChild(avatar);
    wrapper.appendChild(content);

    chatBox.appendChild(wrapper);
    chatBox.scrollTop = chatBox.scrollHeight;

    return wrapper;
}


// Ask question
async function askQuestion() {
    const input = document.getElementById("questionInput");
    const sendBtn = document.getElementById("sendBtn");

    const question = input.value.trim();

    if (!question || sendBtn.disabled) {
        return;
    }

    addMessage(question, "user-message");

    input.value = "";
    sendBtn.disabled = true;

    const loading = addBotMessage("", true);

    try {
        const response = await fetch("/ask", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ question })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Request failed");
        }

        const paragraph = loading.querySelector(".message-content p");
        paragraph.className = "";
        paragraph.textContent = data.answer;

    } catch (error) {
        const paragraph = loading.querySelector(".message-content p");
        paragraph.className = "";
        paragraph.textContent = "Error: " + error.message;

    } finally {
        sendBtn.disabled = false;
        input.focus();
        chatBox.scrollTop = chatBox.scrollHeight;
    }
}


// Clear chat
function clearChat() {
    chatBox.innerHTML = "";

    addBotMessage(
        "Hello! I'm ready to help you. Upload a PDF or TXT document and ask me questions."
    );

    showToast("Chat cleared successfully!", "success");
}


// Load uploaded documents
async function loadDocuments() {
    const documentList = document.getElementById("documentList");
    const documentCount = document.getElementById("documentCount");

    try {
        const response = await fetch("/documents");

        if (!response.ok) {
            throw new Error("Unable to load documents");
        }

        const data = await response.json();

        documentCount.textContent = data.total_documents;
        documentList.innerHTML = "";

        if (data.documents.length === 0) {
            documentList.textContent = "No documents uploaded yet.";
            return;
        }

        data.documents.forEach((doc) => {
            const item = document.createElement("div");
            item.className = "document-item";

            const info = document.createElement("div");
            info.className = "document-info";

            const icon = document.createElement("span");
            icon.className = "document-icon";
            icon.textContent = doc.type === "PDF" ? "📕" : "📄";

            const name = document.createElement("span");
            name.className = "document-name";
            name.textContent = doc.display_name;
            name.title = doc.display_name;

            const deleteBtn = document.createElement("button");
            deleteBtn.className = "delete-document-btn";
            deleteBtn.textContent = "🗑";
            deleteBtn.title = "Delete document";

            deleteBtn.addEventListener("click", () => {
                deleteDocument(doc.filename, deleteBtn);
            });

            info.appendChild(icon);
            info.appendChild(name);

            item.appendChild(info);
            item.appendChild(deleteBtn);

            documentList.appendChild(item);
        });

    } catch (error) {
        documentList.textContent = "Unable to load documents.";
        console.error(error);
    }
}


// Delete individual document
async function deleteDocument(filename, button) {

    const confirmDelete = confirm(
        "Are you sure you want to delete this document?"
    );

    if (!confirmDelete) {
        return;
    }

    button.disabled = true;
    button.textContent = "⏳";

    try {
        const response = await fetch(
            `/documents/${encodeURIComponent(filename)}`,
            {
                method: "DELETE"
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to delete document.");
        }

        showToast("Document deleted successfully!", "success");

        // Refresh sidebar
        await loadDocuments();

    } catch (error) {
        showToast(error.message, "error");

        button.disabled = false;
        button.textContent = "🗑";
    }
}


// Enter key to send question
document.getElementById("questionInput").addEventListener(
    "keydown",
    function(event) {
        if (event.key === "Enter") {
            askQuestion();
        }
    }
);


// Initialize application
checkServer();
loadDocuments();
