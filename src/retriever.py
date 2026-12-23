
import numpy as np

from src.ollama_client import embed
from src.vector_store import load_chunks
from src.config import TOP_K, SIMILARITY_THRESHOLD


def cosine_similarity(query_vector, document_vectors):
    """Calculate cosine similarity between a query and documents."""

    query_norm = np.linalg.norm(query_vector)
    document_norms = np.linalg.norm(document_vectors, axis=1)

    scores = np.dot(document_vectors, query_vector) / (
        document_norms * query_norm
    )

    return scores


def retrieve(query, topic_id="sound", top_k=TOP_K):
    """Retrieve the most relevant chunks for a question."""

    chunks = load_chunks(topic_id)

    query_vector = np.array(embed([query])[0], dtype=np.float32)

    document_vectors = np.array(
        [chunk["embedding"] for chunk in chunks],
        dtype=np.float32,
    )

    scores = cosine_similarity(query_vector, document_vectors)
    if float(np.max(scores)) < SIMILARITY_THRESHOLD:
        return []

    top_indices = np.argsort(scores)[::-1][:top_k]

    results = []

    for index in top_indices:
        result = chunks[index].copy()
        result["score"] = float(scores[index])
        results.append(result)

    return results

