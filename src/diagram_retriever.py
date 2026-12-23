import numpy as np

from src.config import IMAGES_DIR
from src.ollama_client import embed
from src.diagram_store import load_diagram_store


DIAGRAM_THRESHOLD = 0.60


def retrieve_diagram(query):
    """Find the most relevant diagram for a question."""

    diagrams, vectors = load_diagram_store()

    query_vector = np.array(
        embed([query])[0],
        dtype=np.float32,
    )

    query_norm = np.linalg.norm(query_vector)
    vector_norms = np.linalg.norm(vectors, axis=1)

    scores = np.dot(vectors, query_vector) / (
        vector_norms * query_norm
    )

    best_index = int(np.argmax(scores))
    best_score = float(scores[best_index])

    if best_score < DIAGRAM_THRESHOLD:
        return None

    result = diagrams[best_index].copy()
    result["score"] = best_score
    result["path"] = IMAGES_DIR / result["filename"]

    return result