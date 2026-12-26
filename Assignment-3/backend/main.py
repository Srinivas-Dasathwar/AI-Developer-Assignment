
import hashlib

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from pathlib import Path
from uuid import uuid4

from backend.rag import RAGPipeline


# Initialize FastAPI application
app = FastAPI(
    title="RAG Chatbot API",
    description="Document-based Question Answering using RAG",
    version="1.0.0"
)

# Connect frontend static files
app.mount(
    "/static",
    StaticFiles(directory="frontend"),
    name="static"
)

rag = RAGPipeline()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

uploaded_files = {}


# Request model
class QuestionRequest(BaseModel):
    question: str


# Home page
@app.get("/")
def home():
    return FileResponse("frontend/index.html")


# Health check
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "total_chunks": rag.vector_store.count()
    }


# List uploaded documents

@app.get("/documents")
def get_documents():
    documents = []

    for file in UPLOAD_DIR.iterdir():
        if file.is_file() and file.suffix.lower() in [".pdf", ".txt"]:

            # Remove UUID prefix from displayed filename
            original_name = file.name.split("_", 1)[-1]

            documents.append({
                "filename": file.name,
                "display_name": original_name,
                "type": file.suffix.lower().replace(".", "").upper(),
                "size": file.stat().st_size
            })

    return {
        "total_documents": len(documents),
        "documents": documents
    }



# Upload document
@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    extension = Path(file.filename or "").suffix.lower()

    if extension not in [".pdf", ".txt"]:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported."
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    file_hash = hashlib.sha256(content).hexdigest()

    if file_hash in uploaded_files:
        raise HTTPException(
            status_code=409,
            detail="This document has already been uploaded."
        )

    filename = f"{uuid4().hex}_{Path(file.filename).name}"
    file_path = UPLOAD_DIR / filename

    try:
        file_path.write_bytes(content)

        result = rag.ingest_document(str(file_path))

        uploaded_files[file_hash] = filename

        return {
            "message": "Document uploaded successfully!",
            **result
        }

    except Exception as error:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# Ask questions using all uploaded documents
@app.post("/ask")
def ask_question(request: QuestionRequest):
    try:
        result = rag.ask_question(request.question)
        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )



# Delete one uploaded document
@app.delete("/documents/{filename}")
def delete_document(filename: str):

    # Prevent access to files outside uploads folder
    if Path(filename).name != filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename."
        )

    file_path = UPLOAD_DIR / filename

    if not file_path.is_file() or file_path.suffix.lower() not in [".pdf", ".txt"]:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    try:
        # Remove document chunks from ChromaDB
        result = rag.delete_document(filename)

        # Remove physical file
        file_path.unlink()

        # Remove duplicate-upload tracking entry
        for file_hash, stored_filename in list(uploaded_files.items()):
            if stored_filename == filename:
                del uploaded_files[file_hash]

        return {
            "message": "Document deleted successfully!",
            "filename": filename,
            "total_chunks": result["total_chunks"]
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
