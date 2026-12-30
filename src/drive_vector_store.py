
import json

import faiss
import numpy as np

from src.config import VECTOR_STORE_DIR


INDEX_PATH = VECTOR_STORE_DIR / "drive.index"
METADATA_PATH = VECTOR_STORE_DIR / "drive_metadata.json"


def _normalize_embeddings(embeddings):
    """Normalize vectors for cosine similarity search."""

    vectors = np.asarray(embeddings, dtype=np.float32)

    if vectors.ndim != 2 or vectors.shape[0] == 0:
        raise ValueError("Embeddings must be a non-empty 2D array.")

    if not np.isfinite(vectors).all():
        raise ValueError("Embeddings contain invalid values.")

    norms = np.linalg.norm(vectors, axis=1, keepdims=True)

    if np.any(norms == 0):
        raise ValueError("Embeddings contain zero-length vectors.")

    return vectors / norms


def save_drive_chunks(chunks):
    """Save Google Drive chunks in a FAISS index with metadata."""

    if not chunks:
        raise ValueError("No chunks provided.")

    VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)

    embeddings = _normalize_embeddings(
        [chunk["embedding"] for chunk in chunks]
    )

    metadata = []

    for chunk in chunks:
        metadata.append({
            "text": chunk["text"],
            "chunk_index": chunk.get("chunk_index"),
            "page_numbers": chunk.get("page_numbers", []),
            "heading": chunk.get("heading"),
            "block_types": chunk.get("block_types", []),
            "file_id": chunk["file_id"],
            "file_name": chunk["file_name"],
            "mime_type": chunk["mime_type"],
            "modified_time": chunk.get("modified_time"),
        })

    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)

    faiss.write_index(index, str(INDEX_PATH))

    with open(METADATA_PATH, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4, ensure_ascii=False)


def load_drive_store():
    """Load the FAISS index and its corresponding metadata."""

    if not INDEX_PATH.exists() or not METADATA_PATH.exists():
        raise FileNotFoundError("Google Drive vector store does not exist.")

    index = faiss.read_index(str(INDEX_PATH))

    with open(METADATA_PATH, encoding="utf-8") as file:
        metadata = json.load(file)

    if index.ntotal != len(metadata):
        raise ValueError("FAISS index and metadata counts do not match.")

    return index, metadata


def search_drive_chunks(query_embedding, top_k=4):
    """Search Google Drive chunks using cosine similarity."""

    index, metadata = load_drive_store()

    query_vector = _normalize_embeddings([query_embedding])

    scores, indices = index.search(
        query_vector,
        min(top_k, index.ntotal),
    )

    results = []

    for score, index_position in zip(scores[0], indices[0]):
        if index_position < 0:
            continue

        result = metadata[index_position].copy()
        result["score"] = float(score)
        results.append(result)

    return results


def upsert_drive_chunks(chunks):
    """Add or replace chunks belonging to Google Drive files."""

    if not chunks:
        raise ValueError("No chunks provided.")

    new_file_ids = {chunk["file_id"] for chunk in chunks}

    new_metadata = []
    for chunk in chunks:
        new_metadata.append({
            "text": chunk["text"],
            "chunk_index": chunk.get("chunk_index"),
            "page_numbers": chunk.get("page_numbers", []),
            "heading": chunk.get("heading"),
            "block_types": chunk.get("block_types", []),
            "file_id": chunk["file_id"],
            "file_name": chunk["file_name"],
            "mime_type": chunk["mime_type"],
            "modified_time": chunk.get("modified_time"),
        })

    new_vectors = _normalize_embeddings(
        [chunk["embedding"] for chunk in chunks]
    )

    old_metadata = []
    old_vectors = []

    if INDEX_PATH.exists() and METADATA_PATH.exists():
        old_index, old_metadata = load_drive_store()

        for position, metadata in enumerate(old_metadata):
            if metadata["file_id"] not in new_file_ids:
                old_vectors.append(old_index.reconstruct(position))

    elif INDEX_PATH.exists() or METADATA_PATH.exists():
        raise ValueError("Incomplete Drive vector store.")

    if old_vectors:
        old_vectors = np.asarray(old_vectors, dtype=np.float32)

        if old_vectors.shape[1] != new_vectors.shape[1]:
            raise ValueError("Embedding dimensions do not match.")

        vectors = np.vstack([old_vectors, new_vectors])
        metadata = [
            item for item in old_metadata
            if item["file_id"] not in new_file_ids
        ] + new_metadata
    else:
        vectors = new_vectors
        metadata = new_metadata

    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)

    faiss.write_index(index, str(INDEX_PATH))

    with open(METADATA_PATH, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4, ensure_ascii=False)


def remove_drive_file(file_id):
    """Remove all chunks belonging to a Google Drive file."""

    index, metadata = load_drive_store()

    kept_metadata = []
    kept_vectors = []

    for position, chunk in enumerate(metadata):
        if chunk["file_id"] != file_id:
            kept_metadata.append(chunk)
            kept_vectors.append(index.reconstruct(position))

    if kept_vectors:
        vectors = np.asarray(kept_vectors, dtype=np.float32)
        new_index = faiss.IndexFlatIP(vectors.shape[1])
        new_index.add(vectors)
    else:
        new_index = faiss.IndexFlatIP(index.d)

    faiss.write_index(new_index, str(INDEX_PATH))

    with open(METADATA_PATH, "w", encoding="utf-8") as file:
        json.dump(kept_metadata, file, indent=4, ensure_ascii=False)

    return len(metadata) - len(kept_metadata)


def update_drive_file_metadata(file_id, file_name, mime_type, modified_time):
    """Update file metadata without changing its embeddings."""

    index, metadata = load_drive_store()

    updated = False

    for chunk in metadata:
        if chunk["file_id"] == file_id:
            chunk["file_name"] = file_name
            chunk["mime_type"] = mime_type
            chunk["modified_time"] = modified_time
            updated = True

    if updated:
        with open(METADATA_PATH, "w", encoding="utf-8") as file:
            json.dump(metadata, file, indent=4, ensure_ascii=False)

    return updated
