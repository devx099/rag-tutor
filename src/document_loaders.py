
from pathlib import Path

from docx import Document

from src.document_processor import extract_document_blocks


def _make_block(text, block_type="paragraph"):
    """Create a block using the existing chunker's expected format."""

    return {
        "type": block_type,
        "text": text.strip(),
        "page_number": 1,
        "page_numbers": [1],
    }



def load_txt(file_path):
    """Extract text from a TXT file, supporting common encodings."""

    content = Path(file_path).read_bytes()

    if not content:
        raise ValueError("Text file is empty.")

    text = None

    # Detect UTF-16 using its byte-order mark.
    if content.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = content.decode("utf-16")

    # Detect UTF-16 without a byte-order mark.
    elif len(content) >= 4:
        sample = content[:min(len(content), 200)]

        even_nulls = sample[0::2].count(0)
        odd_nulls = sample[1::2].count(0)

        if odd_nulls > len(sample) // 8:
            text = content.decode("utf-16-le")

        elif even_nulls > len(sample) // 8:
            text = content.decode("utf-16-be")

    # Try regular text encodings.
    if text is None:
        for encoding in ("utf-8-sig", "cp1252", "latin-1"):
            try:
                text = content.decode(encoding)
                break
            except UnicodeDecodeError:
                continue

    if text is None:
        raise ValueError("Could not decode text file.")

    text = text.replace("\x00", "").strip()

    if not text:
        raise ValueError("Text file contains no readable content.")

    blocks = []

    for paragraph in text.splitlines():
        paragraph = paragraph.strip()

        if paragraph:
            blocks.append(_make_block(paragraph))

    if not blocks:
        raise ValueError("No readable text found.")

    return blocks



def load_docx(file_path):
    """Extract paragraphs and tables from a DOCX document."""

    try:
        document = Document(file_path)
    except Exception as error:
        raise ValueError(f"Could not read DOCX: {error}") from error

    blocks = []

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()

        if not text:
            continue

        style_name = paragraph.style.name.lower()

        block_type = (
            "heading"
            if style_name.startswith("heading")
            else "paragraph"
        )

        blocks.append(_make_block(text, block_type))

    for table in document.tables:
        for row in table.rows:
            cells = [
                cell.text.strip().replace("\n", " ")
                for cell in row.cells
            ]

            text = " | ".join(cell for cell in cells if cell)

            if text:
                blocks.append(_make_block(text))

    if not blocks:
        raise ValueError("DOCX contains no readable text.")

    return blocks


def load_document(file_path):
    """Load a supported document and return standardized text blocks."""

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(f"Document not found: {file_path}")

    extension = file_path.suffix.lower()

    if extension == ".pdf":
        blocks = extract_document_blocks(file_path)

    elif extension == ".txt":
        blocks = load_txt(file_path)

    elif extension == ".docx":
        blocks = load_docx(file_path)

    else:
        raise ValueError(
            f"Unsupported document format: {extension or 'unknown'}"
        )

    if not blocks:
        raise ValueError("No readable content found in document.")

    return blocks
