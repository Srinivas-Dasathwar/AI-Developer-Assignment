
import chromadb
from pathlib import Path


class VectorStore:

    def __init__(self, collection_name="rag_documents"):
        Path("chroma_db").mkdir(exist_ok=True)

        self.client = chromadb.PersistentClient(
            path="chroma_db"
        )

        self.collection_name = collection_name

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def clear(self):
        """Clear existing records before rebuilding the index."""

        self.client.delete_collection(self.collection_name)

        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def add_documents(self, chunks, embeddings, document_name):

        if not chunks:
            return []

        ids = [
            f"{document_name}_{i}"
            for i in range(len(chunks))
        ]

        self.collection.add(
            ids=ids,
            documents=chunks,
            embeddings=embeddings.tolist(),
            metadatas=[
                {
                    "source": document_name,
                    "chunk": i
                }
                for i in range(len(chunks))
            ]
        )

        return ids

    def delete_document(self, document_name):
        """Delete all chunks belonging to one document."""

        self.collection.delete(
            where={"source": document_name}
        )

    def search(self, query_embedding, top_k=5):

        if self.collection.count() == 0:
            return []

        results = self.collection.query(
            query_embeddings=query_embedding.tolist(),
            n_results=min(top_k, self.collection.count()),
            include=["documents", "metadatas", "distances"]
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        return [
            {
                "text": document,
                "source": metadata.get("source", "Unknown"),
                "chunk": metadata.get("chunk", 0),
                "distance": distance
            }
            for document, metadata, distance
            in zip(documents, metadatas, distances)
        ]

    def count(self):
        return self.collection.count()
