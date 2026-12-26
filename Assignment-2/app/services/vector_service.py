
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma


# Initialize embedding model
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# Initialize text splitter
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=150
)


# Initialize ChromaDB
vector_store = Chroma(
    collection_name="document_collection",
    embedding_function=embeddings,
    persist_directory="./chroma_db"
)


def add_document(text: str, filename: str, chat_id: str = "default"):
    """Split document text and store chunks in ChromaDB."""

    chunks = text_splitter.split_text(text)

    if not chunks:
        return 0

    metadata = [
        {
            "filename": filename,
            "chat_id": chat_id
        }
        for _ in chunks
    ]

    vector_store.add_texts(
        texts=chunks,
        metadatas=metadata
    )

    return len(chunks)


def search_documents(query: str, k: int = 10, chat_id: str = None):
    """Retrieve document chunks belonging to the selected chat."""

    if chat_id:
        data = vector_store.get(
            where={"chat_id": chat_id},
            include=["documents", "metadatas"]
        )
    else:
        data = vector_store.get(
            include=["documents", "metadatas"]
        )

    documents = data.get("documents") or []
    metadatas = data.get("metadatas") or []

    results = []

    for content, metadata in zip(documents, metadatas):
        results.append({
            "content": content,
            "filename": metadata.get("filename", "Unknown"),
            "chat_id": metadata.get("chat_id", "default")
        })

    return results


def delete_document(filename: str, chat_id: str = "default"):
    """Delete a document's chunks from ChromaDB."""

    vector_store.delete(
        where={
            "$and": [
                {"filename": filename},
                {"chat_id": chat_id}
            ]
        }
    )
