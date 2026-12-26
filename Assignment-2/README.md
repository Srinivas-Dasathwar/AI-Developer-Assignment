# AI Document Intelligence Assistant

An AI-powered application that allows users to upload PDF documents, ask questions about their content, and receive context-based answers using Retrieval-Augmented Generation (RAG).

The application also supports multiple chat sessions, chat history management, and individual document management.

## Features

- Upload and process PDF documents.
- Extract text from PDF files.
- Split documents into smaller text chunks.
- Generate embeddings using Sentence Transformers.
- Store and retrieve embeddings using ChromaDB.
- Ask questions about uploaded documents.
- Generate answers using LangChain and Ollama.
- General AI chat functionality.
- Create and manage multiple chat sessions.
- Automatically generate chat titles.
- Save and reopen previous conversations.
- Keep uploaded documents separate for each chat.
- Delete individual PDF documents.
- Delete complete chats and their associated documents.
- Responsive web interface.
- REST API built with FastAPI.

## Technologies Used

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | FastAPI |
| Frontend | HTML, CSS, JavaScript |
| LLM Framework | LangChain |
| Language Model | Qwen 2.5 3B |
| LLM Runtime | Ollama |
| Vector Database | ChromaDB |
| Embedding Model | all-MiniLM-L6-v2 |
| Database | SQLite |
| PDF Processing | PyPDF |
| Testing | Pytest |

## Project Architecture

The application follows a Retrieval-Augmented Generation (RAG) architecture.

1. User creates a chat and uploads a PDF.
2. PyPDF extracts text from the document.
3. Text is divided into smaller chunks.
4. Sentence Transformers generates embeddings.
5. ChromaDB stores the document embeddings with chat-specific metadata.
6. User submits a question.
7. Semantic search retrieves relevant document chunks from the current chat.
8. LangChain sends the retrieved context and question to Qwen through Ollama.
9. The generated answer is displayed in the web interface.
10. Chat messages and conversation history are stored in SQLite.

See [Architecture Documentation](docs/architecture.md).

## Project Structure

```text
AI_Document_Intelligence/
│
├── app/
│   ├── main.py
│   └── services/
│       ├── document_service.py
│       ├── vector_service.py
│       ├── llm_service.py
│       ├── rag_service.py
│       └── chat_service.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── tests/
│   └── test_main.py
│
├── docs/
│   ├── architecture.md
│   └── screenshots/
│
├── uploads/
├── chroma_db/
├── chats.db
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI_Document_Intelligence
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and run Ollama

Install Ollama from https://ollama.com/

Download the required model:

```bash
ollama pull qwen2.5:3b
```

Make sure Ollama is running before starting the application.

### 5. Start the FastAPI backend

From the project root:

```bash
uvicorn app.main:app --reload
```

Backend URL: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### 6. Start the frontend

Open another terminal:

```powershell
cd frontend
python -m http.server 5500
```

Open the application:

http://127.0.0.1:5500

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Home endpoint |
| GET | `/health` | Health check |
| POST | `/chat` | General AI chat |
| POST | `/upload` | Upload PDF to a chat |
| POST | `/search` | Search document chunks |
| POST | `/ask` | Ask questions using RAG |
| GET | `/documents` | List chat documents |
| DELETE | `/documents/{filename}` | Delete an individual PDF |
| POST | `/chats` | Create a new chat |
| GET | `/chats` | List previous chats |
| GET | `/chats/{chat_id}` | Retrieve chat history |
| DELETE | `/chats/{chat_id}` | Delete a chat and its documents |

## Running Tests

Run the test suite from the project root:

```bash
pytest -v
```

**Latest test results:** 6 passed, 0 failed.

## Screenshots

Application screenshots will be available in `docs/screenshots/`.

- Application home page
- PDF upload interface
- Question and answer interface
- Chat history sidebar
- Uploaded documents list
- Document deletion interface

## Future Improvements

- Support for additional document formats.
- Improved retrieval accuracy.
- Document summarization.
- Improved response generation speed.
- Support for larger language models.

## Author

**Srinivas Dasathwar**

B.Tech Computer Engineering

- [LinkedIn](https://linkedin.com/in/dasathwar-srinivas)
- [GitHub](https://github.com/Srinivas-Dasathwar)