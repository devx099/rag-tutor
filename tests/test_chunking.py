from src.document_processor import extract_document_blocks
from src.chunker import chunk_blocks
from src.config import DOCUMENTS_DIR


blocks = extract_document_blocks(DOCUMENTS_DIR / "Sound.pdf")
chunks = chunk_blocks(blocks)

print(f"Total blocks: {len(blocks)}")
print(f"Total chunks: {len(chunks)}")

for index, chunk in enumerate(chunks[:5], start=1):
    print(f"\n--- Chunk {index} ---")
    print(f"Pages: {chunk['page_numbers']}")
    print(f"Heading: {chunk['heading']}")
    print(f"Block types: {chunk['block_types']}")
    print(f"Words: {len(chunk['text'].split())}")
    print(chunk["text"][:500])