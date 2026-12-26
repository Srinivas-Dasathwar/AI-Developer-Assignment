
import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "OS3 AI Chat Assistant"
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

DATABASE_PATH = os.getenv(
    "DATABASE_PATH",
    "data/chat_history.db"
)

SYSTEM_PROMPT = """
You are a helpful AI assistant.

Your responsibilities:
1. Answer questions clearly and accurately.
2. Explain technical concepts in simple language.
3. Help users with Python, programming and AI.
4. Maintain context during conversations.
5. If you do not know something, say so honestly.

Keep responses useful, friendly and easy to understand.
"""
