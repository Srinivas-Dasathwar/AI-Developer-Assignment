
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database import initialize_database
from backend.chat import router as chat_router
from backend.llm_service import check_ollama_connection


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="OS3 AI Chat Assistant",
    description="Conversational AI powered by Ollama and FastAPI",
    version="1.0.0",
    lifespan=lifespan
)

# Development CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(chat_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to OS3 AI Chat Assistant",
        "docs": "/docs"
    }


@app.get("/health")
def health():

    ollama_status = check_ollama_connection()

    return {
        "status": "healthy",
        "application": "OS3 AI Chat Assistant",
        "ollama": ollama_status
    }
