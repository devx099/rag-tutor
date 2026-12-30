
from pathlib import Path

from src.connectors.google_drive import download_drive_file
from src.document_loaders import load_document
from src.chunker import chunk_blocks
from src.embedding_manager import embed_chunks


CACHE_DIR = Path(__file__).resolve().parent.parent / "data" / "drive_cache"


def process_drive_file(file):
    """Download, load, chunk, and embed one Google Drive document."""

    file_id = file["id"]
    file_name = file["name"]
    mime_type = file["mimeType"]

    path = download_drive_file(file, CACHE_DIR)

    blocks = load_document(path)

    if not blocks:
        raise ValueError(f"No readable content in {file_name}.")

    chunks = chunk_blocks(blocks)

    if not chunks:
        raise ValueError(f"No chunks generated for {file_name}.")

    for chunk_index, chunk in enumerate(chunks):
        chunk["chunk_index"] = chunk_index
        chunk["file_id"] = file_id
        chunk["file_name"] = file_name
        chunk["mime_type"] = mime_type
        chunk["modified_time"] = file.get("modifiedTime")

    chunks = embed_chunks(chunks)

    return {
        "file_id": file_id,
        "file_name": file_name,
        "total_blocks": len(blocks),
        "total_chunks": len(chunks),
        "chunks": chunks,
    }
