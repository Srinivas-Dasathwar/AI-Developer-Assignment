
from sentence_transformers import SentenceTransformer

_model = None


def get_model():
    global _model

    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")

    return _model


def chunk_text(text: str, chunk_size: int = 120, overlap: int = 25):
    """Create smaller overlapping text chunks."""

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    words = text.split()
    chunks = []

    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])

        if chunk.strip():
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def generate_embeddings(texts: list[str]):
    """Generate normalized sentence embeddings."""

    if not texts:
        return []

    model = get_model()

    return model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    )
