from src.document_processor import extract_document_blocks
from src.chunker import chunk_blocks
from src.embedding_manager import embed_chunks
from src.vector_store import save_chunks


def process_document(pdf_path, topic_id="sound"):
    """Extract, chunk, embed, and store a chapter PDF."""

    blocks = extract_document_blocks(pdf_path)

    if not blocks:
        raise ValueError("No readable text found in the PDF.")

    chunks = chunk_blocks(blocks)

    if not chunks:
        raise ValueError("No chunks could be generated from the PDF.")

    chunks = embed_chunks(chunks)

    save_chunks(chunks, topic_id)

    return {
        "topic_id": topic_id,
        "total_blocks": len(blocks),
        "total_chunks": len(chunks),
    }
