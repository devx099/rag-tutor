from src.ollama_client import embed


def embed_chunks(chunks):
    """Generate embeddings for document chunks."""

    texts = [chunk["text"] for chunk in chunks]

    embeddings = embed(texts)

    if len(embeddings) != len(chunks):
        raise ValueError("Embedding count does not match chunk count.")

    for chunk, vector in zip(chunks, embeddings):
        chunk["embedding"] = vector

    return chunks
