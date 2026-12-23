
from src.document_processor import extract_document_blocks
from src.chunker import chunk_blocks
from src.embedding_manager import embed_chunks
from src.vector_store import save_chunks, load_chunks
from src.config import DOCUMENTS_DIR


blocks = extract_document_blocks(DOCUMENTS_DIR / "Sound.pdf")
chunks = chunk_blocks(blocks)
chunks = embed_chunks(chunks)

save_chunks(chunks)

loaded_chunks = load_chunks()

print(f"Saved and loaded chunks: {len(loaded_chunks)}")
print(f"Embedding dimensions: {len(loaded_chunks[0]['embedding'])}")
print(f"First chunk heading: {loaded_chunks[0]['heading']}")

