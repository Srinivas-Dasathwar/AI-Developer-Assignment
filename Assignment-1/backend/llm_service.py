
import ollama

from backend.config import (
    OLLAMA_MODEL,
    OLLAMA_HOST,
    SYSTEM_PROMPT
)

client = ollama.Client(host=OLLAMA_HOST)


def generate_response(messages):

    conversation = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    conversation.extend(messages)

    result = client.chat(
        model=OLLAMA_MODEL,
        messages=conversation
    )

    return result["message"]["content"]


def check_ollama_connection():
    try:
        result = client.list()

        models = [
            model.model
            for model in result.models
        ]

        return {
            "connected": True,
            "model_available": any(
                name.split(":")[0] == OLLAMA_MODEL.split(":")[0]
                for name in models
            ),
            "models": models
        }

    except Exception as error:
        return {
            "connected": False,
            "model_available": False,
            "error": str(error)
        }
