from src.ollama_client import embed
from src.drive_vector_store import search_drive_chunks, load_drive_store
from src.config import TOP_K


DRIVE_SIMILARITY_THRESHOLD = 0.57


def retrieve_drive(query, top_k=TOP_K):
    """Retrieve relevant chunks and adjacent context from the best match."""

    query_embedding = embed([query])[0]

    results = search_drive_chunks(
        query_embedding,
        top_k=top_k,
    )

    relevant_results = [
        result
        for result in results
        if result["score"] >= DRIVE_SIMILARITY_THRESHOLD
    ]

    if not relevant_results:
        return []

    # Expand only the highest-ranked document match.
    best_match = relevant_results[0]

    _, metadata = load_drive_store()

    file_chunks = [
        chunk
        for chunk in metadata
        if chunk["file_id"] == best_match["file_id"]
    ]

    file_chunks.sort(key=lambda chunk: chunk["chunk_index"])

    best_index = best_match["chunk_index"]

    expanded_results = []

    for chunk in file_chunks:
        chunk_index = chunk["chunk_index"]

        if abs(chunk_index - best_index) <= 1:
            expanded_results.append(chunk.copy())

    # Keep the original similarity-ranked results first.
    selected = []
    seen = set()

    for result in relevant_results + expanded_results:
        key = (result["file_id"], result["chunk_index"])

        if key not in seen:
            selected.append(result)
            seen.add(key)

    return selected