
from pathlib import Path

from src.document_loaders import load_document

ROOT = Path(
    "data/nimbus_test/nimbus_sample_data/drive_upload"
)

for file_path in sorted(ROOT.rglob("*")):
    if not file_path.is_file():
        continue

    if file_path.suffix.lower() not in {".pdf", ".txt", ".docx"}:
        continue

    print(f"\n{'=' * 60}")
    print(f"File: {file_path.relative_to(ROOT)}")

    try:
        blocks = load_document(file_path)

        total_chars = sum(
            len(block["text"]) for block in blocks
        )

        print(f"Blocks: {len(blocks)}")
        print(f"Characters: {total_chars}")
        print(f"Preview: {blocks[0]['text'][:120]}")
        print("STATUS: SUCCESS")

    except Exception as error:
        print(f"STATUS: SKIPPED")
        print(f"Reason: {error}")
