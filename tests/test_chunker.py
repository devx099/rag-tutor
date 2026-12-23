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


word_counts = [len(chunk["text"].split()) for chunk in chunks]

print("\n--- Chunk Statistics ---")
print(f"Minimum words: {min(word_counts)}")
print(f"Maximum words: {max(word_counts)}")
print(f"Average words: {sum(word_counts) / len(word_counts):.1f}")
print(f"Chunks over 140 words: {sum(count > 140 for count in word_counts)}")