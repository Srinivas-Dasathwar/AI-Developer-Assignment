
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path
import shutil

from app.services.llm_service import generate_response
from app.services.document_service import extract_pdf_text
from app.services.vector_service import (
    add_document,
    search_documents,
    delete_document
)
from app.services.rag_service import answer_from_documents
from app.services.chat_service import (
    initialize_database,
    create_chat,
    get_all_chats,
    get_chat,
    save_message,
    get_chat_messages,
    delete_chat,
    update_chat_title
)


# Application configuration
app = FastAPI(
    title="AI Document Intelligence Assistant",
    description="Upload documents and ask questions using AI",
    version="2.0.0"
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Initialize database
@app.on_event("startup")
def startup_event():
    initialize_database()


# Request models
class ChatRequest(BaseModel):
    question: str
    chat_id: str | None = None


class ChatMessageRequest(BaseModel):
    chat_id: str
    question: str


# Maximum PDF size: 10 MB
MAX_FILE_SIZE = 10 * 1024 * 1024


# Generate chat title from first question
def generate_chat_title(question: str) -> str:
    title = " ".join(question.strip().split())

    if len(title) > 35:
        title = title[:35].rsplit(" ", 1)[0] + "..."

    return title or "New Chat"


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "AI Document Intelligence Assistant is running!"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# General AI chat endpoint
@app.post("/chat")
def chat(request: ChatRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:
        if request.chat_id and not get_chat(request.chat_id):
            raise HTTPException(
                status_code=404,
                detail="Chat not found"
            )

        answer = generate_response(request.question)

        if request.chat_id:
            save_message(
                request.chat_id,
                "user",
                request.question
            )

            save_message(
                request.chat_id,
                "assistant",
                answer
            )

        return {
            "question": request.question,
            "answer": answer
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="AI response failed. Please check Ollama."
        )


# PDF upload endpoint
@app.post("/upload")
async def upload_document(
    chat_id: str = Form(...),
    file: UploadFile = File(...)
):

    if not get_chat(chat_id):
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    filename = Path(file.filename).name

    upload_dir = Path("uploads") / chat_id
    upload_dir.mkdir(parents=True, exist_ok=True)

    file_path = upload_dir / filename

    try:
        file_content = await file.read()

        if len(file_content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail="File size cannot exceed 10 MB"
            )

        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty"
            )

        with open(file_path, "wb") as buffer:
            buffer.write(file_content)

        extracted_text = extract_pdf_text(str(file_path))

        if not extracted_text.strip():
            file_path.unlink(missing_ok=True)

            raise HTTPException(
                status_code=400,
                detail="No readable text found in the PDF"
            )

        chunks_added = add_document(
            extracted_text,
            filename,
            chat_id
        )

        return {
            "filename": filename,
            "message": "PDF uploaded successfully",
            "chunks_added": chunks_added
        }

    except HTTPException:
        raise

    except Exception:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="PDF processing failed. Please check the file."
        )

    finally:
        await file.close()


# Semantic search endpoint
@app.post("/search")
def search_document(request: ChatMessageRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Search query cannot be empty"
        )

    if not get_chat(request.chat_id):
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    try:
        results = search_documents(
            request.question,
            k=4,
            chat_id=request.chat_id
        )

        return {
            "question": request.question,
            "results": results
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Document search failed."
        )


# RAG question-answering endpoint
@app.post("/ask")
def ask_document(request: ChatMessageRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    if not get_chat(request.chat_id):
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    try:
        # Save user question
        save_message(
            request.chat_id,
            "user",
            request.question
        )

        # Generate title from first question only
        chat = get_chat(request.chat_id)

        if chat and chat["title"] == "New Chat":
            title = generate_chat_title(request.question)

            update_chat_title(
                request.chat_id,
                title
            )

        # Generate answer using current chat documents
        result = answer_from_documents(
            request.question,
            request.chat_id
        )

        # Save assistant response
        save_message(
            request.chat_id,
            "assistant",
            result["answer"]
        )

        return result

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Document question answering failed."
        )


# List documents belonging to a chat
@app.get("/documents")
def list_documents(chat_id: str):

    if not get_chat(chat_id):
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    upload_dir = Path("uploads") / chat_id
    upload_dir.mkdir(parents=True, exist_ok=True)

    documents = []

    for file_path in upload_dir.iterdir():

        if file_path.is_file() and file_path.suffix.lower() == ".pdf":

            documents.append({
                "filename": file_path.name,
                "size_kb": round(
                    file_path.stat().st_size / 1024, 2
                )
            })

    return {
        "total_documents": len(documents),
        "documents": documents
    }


# Delete an individual document from a chat
@app.delete("/documents/{filename}")
def delete_uploaded_document(
    filename: str,
    chat_id: str
):

    if not get_chat(chat_id):
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    safe_filename = Path(filename).name

    if safe_filename != filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename"
        )

    upload_dir = Path("uploads") / chat_id
    file_path = upload_dir / safe_filename

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    try:
        delete_document(
            safe_filename,
            chat_id
        )

        file_path.unlink()

        return {
            "message": f"{safe_filename} deleted successfully"
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to delete document"
        )


# Create a new chat
@app.post("/chats")
def new_chat():
    return create_chat()


# Get all previous chats
@app.get("/chats")
def list_chats():
    return {
        "chats": get_all_chats()
    }


# Get messages from a particular chat
@app.get("/chats/{chat_id}")
def get_chat_history(chat_id: str):

    chat = get_chat(chat_id)

    if not chat:
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    return {
        "chat": chat,
        "messages": get_chat_messages(chat_id)
    }


# Delete a chat and its documents
@app.delete("/chats/{chat_id}")
def remove_chat(chat_id: str):

    chat = get_chat(chat_id)

    if not chat:
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    upload_dir = Path("uploads") / chat_id

    try:
        # Delete all vector chunks belonging to this chat
        if upload_dir.exists():

            for file_path in upload_dir.iterdir():

                if file_path.is_file() and file_path.suffix.lower() == ".pdf":
                    delete_document(
                        file_path.name,
                        chat_id
                    )

            shutil.rmtree(upload_dir)

        # Delete chat messages and database record
        delete_chat(chat_id)

        return {
            "message": "Chat and its documents deleted successfully"
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to delete chat"
        )
