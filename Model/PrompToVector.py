
from pathlib import Path

_model = None


def _get_model():
    global _model

    if _model is None:
        from sentence_transformers import SentenceTransformer

        model_dir = Path(__file__).parent / "multilingual-MiniLM-L12-v2"
        _model = SentenceTransformer(
            str(model_dir),
            local_files_only=True
        )

    return _model


def text_to_vector(text: str) -> list[float]:
    """Convert text into a list of embedding values."""
    embedding = _get_model().encode(text)
    return embedding.tolist()


def texts_to_vectors(texts: list[str]) -> list[list[float]]:
    """Convert multiple texts into embeddings using one model call."""
    embeddings = _get_model().encode(
        texts,
        batch_size=256,
        show_progress_bar=True,
        normalize_embeddings=True
    )
    return embeddings.tolist()
