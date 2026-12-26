
from pathlib import Path

from backend.document_loader import load_document
from backend.embeddings import chunk_text, generate_embeddings
from backend.vector_store import VectorStore
from backend.llm_service import generate_answer


class RAGPipeline:

    def __init__(self):
        self.vector_store = VectorStore()

    def ingest_document(self, file_path: str):

        text = load_document(file_path)

        chunks = chunk_text(
            text,
            chunk_size=120,
            overlap=25
        )

        embeddings = generate_embeddings(chunks)

        filename = Path(file_path).name

        self.vector_store.add_documents(
            chunks,
            embeddings,
            filename
        )

        return {
            "filename": filename,
            "chunks_created": len(chunks),
            "total_documents": self.vector_store.count()
        }

    def delete_document(self, filename: str):
        """Delete one document and its stored chunks."""

        self.vector_store.delete_document(filename)

        return {
            "message": "Document deleted successfully!",
            "filename": filename,
            "total_chunks": self.vector_store.count()
        }

    def ask_question(self, question: str):

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        query_embedding = generate_embeddings([question])[0]

        results = self.vector_store.search(
            query_embedding,
            top_k=8
        )

        if not results:
            return {
                "answer": "No documents have been uploaded yet.",
                "sources": []
            }

        context = "\n\n".join(
            f"Source: {item['source']}\n"
            f"Content: {item['text']}"
            for item in results
        )

        answer = generate_answer(question, context)

        return {
            "answer": answer,
            "sources": results
        }
