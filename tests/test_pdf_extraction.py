from src.document_processor import extract_document_blocks
from src.config import DOCUMENTS_DIR


blocks = extract_document_blocks(DOCUMENTS_DIR / "Sound.pdf")

print(f"Total blocks: {len(blocks)}")

for block in blocks[:10]:
    print(f"\nPage: {block['page_numbers']}")
    print(f"Type: {block['type']}")
    print(block["text"])