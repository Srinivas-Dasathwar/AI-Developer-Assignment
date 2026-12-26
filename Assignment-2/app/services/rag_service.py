
from app.services.vector_service import search_documents
from app.services.llm_service import llm


def answer_from_documents(question: str, chat_id: str):
    results = search_documents(
        question,
        k=10,
        chat_id=chat_id
    )

    if not results:
        return {
            "question": question,
            "answer": "No documents found in this chat. Please upload a PDF first."
        }

    # Get unique PDF filenames
    filenames = list(dict.fromkeys(
        doc["filename"] for doc in results
    ))

    question_lower = question.lower()

    # Handle PDF filename questions directly
    filename_keywords = [
        "pdf name",
        "file name",
        "filename",
        "document name",
        "uploaded file name",
        "name of the pdf"
    ]

    if any(keyword in question_lower for keyword in filename_keywords):
        if len(filenames) == 1:
            answer = f"The uploaded PDF name is: {filenames[0]}"
        else:
            answer = "The uploaded PDF files are: " + ", ".join(filenames)

        return {
            "question": question,
            "answer": answer
        }

    # Prepare document context
    context = "\n\n".join(
        doc["content"] for doc in results
    )

    # Handle document summary questions
    summary_keywords = [
        "describe",
        "summarize",
        "summary",
        "what is this pdf about",
        "what does this document contain",
        "explain the document"
    ]

    is_summary = any(
        keyword in question_lower
        for keyword in summary_keywords
    )

    if is_summary:
        instruction = """
Provide a clear and useful summary of the uploaded PDF.
Explain its main topic, important information, and key points.
Use simple language.
"""
    else:
        instruction = """
Answer the user's question using only the uploaded PDF content.
Do not invent information.
If the answer is unavailable, say:
The answer was not found in the uploaded documents.
"""

    prompt = f"""
You are an AI document assistant.

{instruction}

Document Context:
{context}

Question: {question}

Answer:
"""

    response = llm.invoke(prompt)

    return {
        "question": question,
        "answer": response.content
    }
