import json

import numpy as np

from src.config import IMAGES_DIR
from src.ollama_client import embed


METADATA_PATH = IMAGES_DIR / "metadata.json"
EMBEDDINGS_PATH = IMAGES_DIR / "embeddings.npy"


def build_diagram_store():
    """Generate and save diagram description embeddings."""

    with open(METADATA_PATH) as file:
        diagrams = json.load(file)

    descriptions = [
        diagram["description"]
        for diagram in diagrams
    ]

    embeddings = embed(descriptions)

    np.save(
        EMBEDDINGS_PATH,
        np.array(embeddings, dtype=np.float32),
    )


def load_diagram_store():
    """Load diagram metadata and embeddings."""

    with open(METADATA_PATH) as file:
        diagrams = json.load(file)

    embeddings = np.load(EMBEDDINGS_PATH)

    if len(diagrams) != len(embeddings):
        raise ValueError("Diagram metadata and embeddings do not match.")

    return diagrams, embeddings
