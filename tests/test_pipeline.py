from src.config import DOCUMENTS_DIR
from src.pipeline import process_document


pdf_path = DOCUMENTS_DIR / "Sound.pdf"

result = process_document(pdf_path, topic_id="sound")

print(result)
