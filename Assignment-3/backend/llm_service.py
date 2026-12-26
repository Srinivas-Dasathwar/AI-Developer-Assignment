
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:3b"


def generate_answer(question: str, context: str) -> str:
    """Generate an answer using retrieved document context."""

    prompt = f"""
You are an accurate document-based AI assistant.

Answer the user's question using the provided document context.

Instructions:
1. Search all provided context carefully before answering.
2. For personal questions, look for names, education,
   contact details, skills and work experience.
3. Give direct and specific answers.
4. Do not invent or assume information.
5. If the information is not available, say:
   "I could not find this information in the uploaded documents."
6. Keep answers simple and clear.

Document Context:
{context}

User Question:
{question}

Answer:
"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        return response.json()["response"].strip()

    except requests.RequestException as error:
        raise RuntimeError(f"Ollama connection failed: {error}")
