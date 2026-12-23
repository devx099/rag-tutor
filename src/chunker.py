
from src.config import CHUNK_SIZE, CHUNK_OVERLAP


def chunk_blocks(blocks):
    """Create word-based overlapping chunks with metadata."""

    chunks = []
    current_words = []
    current_pages = set()
    current_types = set()
    current_heading = None

    def save_chunk():
        if not current_words:
            return

        chunks.append({
            "text": " ".join(current_words),
            "page_numbers": sorted(current_pages),
            "heading": current_heading,
            "block_types": list(current_types),
        })

    for block in blocks:
        text = block["text"].strip()

        if not text:
            continue

        if block["type"] == "heading":
            save_chunk()

            current_words = []
            current_pages = set()
            current_types = set()
            current_heading = text
            continue

        words = text.split()

        for word in words:
            current_words.append(word)
            current_pages.update(block["page_numbers"])
            current_types.add(block["type"])

            if len(current_words) >= CHUNK_SIZE:
                save_chunk()

                current_words = current_words[-CHUNK_OVERLAP:]
                current_pages = set(block["page_numbers"])
                current_types = {block["type"]}

    save_chunk()

    return chunks
