
# AI Chat Assistant

## Project Overview

AI Chat Assistant is a web-based chatbot powered by a locally running Qwen 2.5 3B language model using Ollama.

The application allows users to interact with an AI assistant through a web interface. It uses FastAPI for backend APIs and SQLite to store conversation history.

## Technologies Used

- Python
- FastAPI
- Ollama
- Qwen 2.5 3B
- SQLite
- HTML
- CSS
- JavaScript

## Features

- AI-powered chat
- REST API integration
- Session-based conversations
- Persistent chat history
- SQLite database storage
- Loading indicators
- Backend health check
- Configurable API URL
- New conversation support
- Error handling

## Project Structure

OS3-Set01-Chat-Application/
│
├── backend/
│   ├── main.py
│   ├── chat.py
│   ├── database.py
│   ├── llm_service.py
│   └── config.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
│
├── data/
├── .env
├── .gitignore
├── requirements.txt
└── README.md

## Requirements

- Python 3.10+
- Ollama
- Qwen 2.5 3B model

## Installation

1. Clone or download the project.
2. Create and activate a Python virtual environment.
3. Install dependencies:

pip install -r requirements.txt

4. Download the model:

ollama pull qwen2.5:3b

5. Start Ollama.

## Run Backend

uvicorn backend.main:app --reload

Backend URL:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

## Run Frontend

Open a second terminal and navigate to the frontend folder.

python -m http.server 5500

Open:

http://127.0.0.1:5500

## API Endpoints

| Method | Endpoint | Purpose |
| POST | /chat | Send a message |
| GET | /health | Check backend health |
| GET | /chat/history/{session_id} | Retrieve chat history |

## Database

SQLite stores conversation messages, including:
- Session ID
- Message role
- Message content
- Creation timestamp

## AI Model

Model: Qwen 2.5 3B

Runtime: Ollama

The model runs locally on the computer.

## Future Improvements

- User authentication
- Multiple conversation management
- Streaming AI responses
- Export chat history
