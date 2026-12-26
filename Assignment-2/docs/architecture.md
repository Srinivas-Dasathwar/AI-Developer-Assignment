# AI Document Intelligence Assistant – Architecture

```mermaid
flowchart TD
    A[User] --> B[Web Frontend]
    B --> C[FastAPI Backend]

    C --> D[Document Upload API]
    C --> E[Question API]

    D --> F[PDF Text Extraction]
    F --> G[Text Chunking]
    G --> H[Sentence Transformers Embeddings]
    H --> I[(ChromaDB Vector Store)]

    E --> J[Semantic Search]
    J --> I
    I --> K[Relevant Document Context]
    K --> L[LangChain RAG Pipeline]
    L --> M[Ollama - Qwen 2.5 3B]
    M --> N[Generated Answer]
    N --> B