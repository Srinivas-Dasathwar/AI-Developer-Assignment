
from pathlib import Path
from backend.rag import RAGPipeline


rag = RAGPipeline()

# Remove old test records and old chunks
rag.vector_store.clear()

upload_dir = Path("uploads")

files = [
    file for file in upload_dir.iterdir()
    if file.is_file() and file.suffix.lower() in [".pdf", ".txt"]
]

if not files:
    print("No PDF or TXT documents found.")
else:
    for file in files:
        try:
            result = rag.ingest_document(str(file))
            print("Successfully indexed:", result)

        except Exception as error:
            print(f"Could not index {file.name}: {error}")

print("\nDatabase rebuilding completed.")
print("Total stored chunks:", rag.vector_store.count())
