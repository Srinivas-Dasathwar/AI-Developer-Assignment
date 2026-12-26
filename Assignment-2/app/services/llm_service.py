
from langchain_ollama import ChatOllama
import time

llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0.3,
    num_predict=256,
    num_ctx=2048
)

def generate_response(question: str) -> str:
    start = time.time()

    response = llm.invoke(question)

    end = time.time()

    print(f"LLM processing time: {end - start:.2f} seconds")

    return response.content
