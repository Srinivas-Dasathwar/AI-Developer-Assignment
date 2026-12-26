
from pathlib import Path
from pypdf import PdfReader


def load_pdf(file_path: str) -> str:
    """Extract text from a PDF file."""
    reader = PdfReader(file_path)

    text = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text.append(page_text)

    return "\n".join(text).strip()


def load_txt(file_path: str) -> str:
    """Extract text from a TXT file."""
    return Path(file_path).read_text(encoding="utf-8").strip()


def load_document(file_path: str) -> str:
    """Load PDF or TXT documents."""
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = path.suffix.lower()

    if extension == ".pdf":
        text = load_pdf(file_path)
    elif extension == ".txt":
        text = load_txt(file_path)
    else:
        raise ValueError("Only PDF and TXT files are supported.")

    if not text:
        raise ValueError("The document contains no extractable text.")

    return text
