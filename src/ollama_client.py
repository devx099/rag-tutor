import requests

from src.config import (
    OLLAMA_BASE_URL,
    CHAT_MODEL,
    EMBEDDING_MODEL,
)


def embed(texts: list[str]) -> list[list[float]]:
    """Generate embeddings for a list of texts."""

    if not texts:
        return []

    response = requests.post(
        f"{OLLAMA_BASE_URL}/api/embed",
        json={
            "model": EMBEDDING_MODEL,
            "input": texts,
        },
        timeout=120,
    )

    response.raise_for_status()

    return response.json()["embeddings"]


def chat(system: str, user: str) -> str:
    """Generate a response using the configured chat model."""

    response = requests.post(
        f"{OLLAMA_BASE_URL}/api/chat",
        json={
            "model": CHAT_MODEL,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "stream": False,
            "think": False,
        },
        timeout=300,
    )

    response.raise_for_status()

    return response.json()["message"]["content"]

