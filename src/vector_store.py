
import json

import numpy as np

from src.config import VECTOR_STORE_DIR


def save_chunks(chunks, topic_id="sound"):
    """Save chunk metadata and embeddings locally."""

    VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)

    metadata = []
    embeddings = []

    for chunk in chunks:
        metadata.append({
            "text": chunk["text"],
            "page_numbers": chunk["page_numbers"],
            "heading": chunk["heading"],
            "block_types": chunk["block_types"],
        })

        embeddings.append(chunk["embedding"])

    np.save(
        VECTOR_STORE_DIR / f"{topic_id}_embeddings.npy",
        np.array(embeddings, dtype=np.float32),
    )

    with open(VECTOR_STORE_DIR / f"{topic_id}_metadata.json", "w") as file:
        json.dump(metadata, file, indent=4)


def load_chunks(topic_id="sound"):
    """Load saved chunks and embeddings."""

    embeddings = np.load(
        VECTOR_STORE_DIR / f"{topic_id}_embeddings.npy"
    )

    with open(VECTOR_STORE_DIR / f"{topic_id}_metadata.json") as file:
        metadata = json.load(file)

    if len(embeddings) != len(metadata):
        raise ValueError("Metadata and embedding counts do not match.")

    for chunk, vector in zip(metadata, embeddings):
        chunk["embedding"] = vector

    return metadata

