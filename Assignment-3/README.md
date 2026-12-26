
# DocuMind – RAG-Based Document Question Answering Chatbot

## Project Overview

DocuMind is an AI-powered Retrieval-Augmented Generation (RAG) chatbot that allows users to upload PDF and TXT documents and ask questions based on their content.

It retrieves relevant information from uploaded documents and uses a Large Language Model (LLM) to generate context-based answers.

## Features

- Upload PDF and TXT documents.
- Extract text from uploaded documents.
- Split documents into smaller text chunks.
- Generate embeddings using Sentence Transformers.
- Store document embeddings using ChromaDB.
- Retrieve relevant information from all uploaded documents.
- Generate answers using the Ollama LLM.
- Display uploaded documents in the sidebar.
- Delete individual uploaded documents.
- Remove deleted document chunks from ChromaDB.
- Prevent duplicate uploads during the current server session.
- Validate unsupported and empty files.
- Interactive web-based chat interface.
- Clear chat conversations.
- Display backend server status.

## Technologies Used

- Python
- FastAPI
- ChromaDB
- Sentence Transformers
- Ollama (Qwen 2.5:3B)
- HTML
- CSS
- JavaScript
- PyPDF
- Uvicorn

## Project Structure

```text
RAG_Chatbot/
│
├── backend/
│   ├── main.py
│   ├── rag.py
│   ├── document_loader.py
│   ├── embeddings.py
│   ├── vector_store.py
│   └── llm_service.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
│
├── uploads/
├── tests/
├── chroma_db/
├── reindex_documents.py
├── test_pipeline.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd RAG_Chatbot
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Install Ollama

Download Ollama:

https://ollama.com/

Pull the required model:

```bash
ollama pull qwen2.5:3b
```

Make sure Ollama is running before starting the chatbot.

### 6. Start the Application

```bash
python -m uvicorn backend.main:app --reload
```

## Access the Application

- **Web Application:** http://127.0.0.1:8000
- **API Documentation:** http://127.0.0.1:8000/docs
- **Health Check:** http://127.0.0.1:8000/health

## How It Works

1. User uploads a PDF or TXT document.
2. The system extracts text from the document.
3. Extracted text is divided into smaller chunks.
4. Sentence Transformers generate vector embeddings.
5. ChromaDB stores the embeddings.
6. User asks a question through the chatbot.
7. The system searches all uploaded documents for relevant chunks.
8. Ollama generates an answer using the retrieved context.
9. The chatbot displays the generated answer.

## Document Management

- Users can view all uploaded documents in the sidebar.
- Users can upload multiple PDF and TXT documents.
- Users can delete individual documents.
- Deleting a document removes its file and associated vector records.

## Testing

The following features have been tested:

- PDF and TXT document uploads.
- Unsupported file validation.
- Empty file validation.
- Duplicate upload detection during the current server session.
- Question answering.
- Document retrieval.
- Missing information handling.
- Backend health check.
- Uploaded document listing.
- Individual document deletion.
- Removal of deleted document chunks.

## Future Improvements

- Persistent duplicate document detection.
- Support for additional document formats.
- Improved retrieval accuracy.
- User authentication.
- Chat history management.
- Improved answer citations.
- Deployment to a cloud platform.

## Author

**Srinivas Dasathwar**

B.Tech – Computer Engineering
