from src.document_processor import extract_document_blocks
from src.chunker import chunk_blocks
from src.embedding_manager import embed_chunks
from src.config import DOCUMENTS_DIR


blocks = extract_document_blocks(DOCUMENTS_DIR / "Sound.pdf")
chunks = chunk_blocks(blocks)

embedded_chunks = embed_chunks(chunks)

print(f"Total chunks: {len(embedded_chunks)}")
print(f"Embedding dimensions: {len(embedded_chunks[0]['embedding'])}")

print("\nFirst embedding preview:")
print(embedded_chunks[0]["embedding"][:10])