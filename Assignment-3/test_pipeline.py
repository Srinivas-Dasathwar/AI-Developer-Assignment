
from backend.rag import RAGPipeline

rag = RAGPipeline()

# Upload sample document
result = rag.ingest_document("uploads/sample.txt")

print("\nDocument Ingestion:")
print(result)

# Ask a question
response = rag.ask_question(
    "What is Retrieval-Augmented Generation?"
)

print("\nChatbot Answer:")
print(response["answer"])

print("\nRetrieved Sources:")
for source in response["sources"]:
    print(source)
