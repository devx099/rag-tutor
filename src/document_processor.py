import hashlib
import re
from collections import Counter

import pymupdf


def _merge_drop_caps(blocks):
    """Merge large decorative initial letters with adjacent text."""

    consumed = set()

    for cap_index, cap in enumerate(blocks):
        cap_text = cap["text"].strip()

        # A drop cap should be a single uppercase letter.
        if len(cap_text) != 1 or not cap_text.isalpha():
            continue

        if not cap_text.isupper():
            continue

        cap_font_size = max(
            span["size"] for span in cap["spans"]
        )

        if cap_font_size < 30:
            continue

        cx0, cy0, cx1, cy1 = cap["bbox"]

        candidates = []

        for neighbor_index, neighbor in enumerate(blocks):
            if neighbor_index == cap_index:
                continue

            if neighbor_index in consumed:
                continue

            neighbor_text = neighbor["text"].strip()

            if not neighbor_text:
                continue

            # The neighboring text should begin with a lowercase letter.
            if not neighbor_text[0].islower():
                continue

            nx0, ny0, nx1, ny1 = neighbor["bbox"]

            horizontal_gap = nx0 - cx1

            if not -2 <= horizontal_gap <= 10:
                continue

            # The two blocks must overlap vertically.
            vertical_overlap = min(cy1, ny1) - max(cy0, ny0)
            if vertical_overlap <= 0:
                continue

            neighbor_font_size = neighbor["spans"][0]["size"]

            if cap_font_size < neighbor_font_size * 2.5:
                continue

            candidates.append((horizontal_gap, neighbor_index))

        if candidates:
            _, neighbor_index = min(candidates)

            neighbor = blocks[neighbor_index]

            neighbor["text"] = (
                cap_text + neighbor["text"].lstrip()
            )

            consumed.add(cap_index)

    return [
        block
        for index, block in enumerate(blocks)
        if index not in consumed
    ]


def _get_page_hash(page):
    """Create a fingerprint of a rendered PDF page."""

    pixmap = page.get_pixmap(alpha=False)

    hasher = hashlib.sha256()
    hasher.update(f"{pixmap.width}x{pixmap.height}".encode())
    hasher.update(pixmap.samples)

    return hasher.hexdigest()


def _dedupe_lines(text):
    """Remove consecutive duplicate lines and repeated line prefixes."""

    cleaned_lines = []

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        if cleaned_lines and line == cleaned_lines[-1]:
            continue

        # Handle repeated labels at the beginning of a line.
        if cleaned_lines:
            previous = cleaned_lines[-1]

            if line.startswith(previous) and previous.endswith(":"):
                line = line[len(previous):].strip()

        if line:
            cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


def _normalize_margin_text(text):
    """Normalize text so changing page numbers don't affect matching."""

    text = re.sub(r"\d+", "#", text.strip())
    text = re.sub(r"\s+", " ", text)

    return text.casefold()

def _join_wrapped_lines(text):
    """Join visual line breaks within a single paragraph."""

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    return re.sub(r"\s+", " ", " ".join(lines)).strip()


def _find_repeated_margin_blocks(document):
    """Identify repeated short text blocks near page margins."""

    occurrences = Counter()

    for page in document:
        page_height = page.rect.height

        page_blocks = set()

        for block in page.get_text("blocks"):
            if block[6] != 0:
                continue

            x0, y0, x1, y1 = block[:4]
            text = block[4].strip()

            # Only inspect short blocks near the physical bottom.
            if y0 < page_height * 0.88:
                continue

            if y1 - y0 > 30 or len(text) > 80:
                continue

            normalized = _normalize_margin_text(text)

            if normalized:
                page_blocks.add(normalized)

        occurrences.update(page_blocks)

    minimum_pages = max(3, (document.page_count + 3) // 4)

    return {
        text
        for text, count in occurrences.items()
        if count >= minimum_pages
    }

def _is_heading_continuation(text):
    """Check whether a block looks like a continuation of a heading."""

    words = text.strip().split()

    if not words or len(words) > 4:
        return False

    return all(
        word.isupper() or word in {"OF", "IN", "THE", "AND", "A"}
        for word in words
    )

def _classify_block(block):
    """Classify a PDF text block using text and font information."""

    text = block["text"].strip()

    spans = block["spans"]

    font_size = max(span["size"] for span in spans)

    # Decorative chapter titles.
    if font_size >= 30:
        return "decorative"

    # Numbered section headings, e.g. 11.1 Production of Sound.
    if re.match(r"^\d{1,2}\.\d+(?:\.\d+)?\s+", text):
        return "heading"

    # Activity labels.
    if re.match(r"^Activity\s+", text, re.IGNORECASE):
        return "activity"

    # Figure captions.
    if re.match(r"^Fig(?:ure)?\.?\s*\d+", text, re.IGNORECASE):
        return "caption"

    # Bullet lists.
    if text.startswith(("•", "▪", "–", "-")):
        return "list"

    # Default classification.
    return "paragraph"


def _classify_blocks(blocks):
    """Classify blocks while considering neighboring blocks."""

    classifications = []

    for index, block in enumerate(blocks):
        block_type = _classify_block(block)

        if index > 0 and block_type == "paragraph":
            previous = blocks[index - 1]
            previous_type = classifications[index - 1]

            previous_bottom = previous["bbox"][3]
            current_top = block["bbox"][1]

            vertical_gap = current_top - previous_bottom

            current_text = block["text"].strip()

            # Detect a continuation of a figure caption.
            if (
                previous_type == "caption"
                and current_text
                and current_text[0].islower()
                and 0 <= vertical_gap <= 6
            ):
                block_type = "caption"

        classifications.append(block_type)

    return classifications

def merge_paragraphs(blocks):
    """Merge consecutive paragraph blocks while preserving page metadata."""

    merged = []

    for block in blocks:
        if (
            merged
            and merged[-1]["type"] == "paragraph"
            and block["type"] == "paragraph"
        ):
            merged[-1]["text"] += " " + block["text"]
            if block["page_number"] not in merged[-1]["page_numbers"]:
                merged[-1]["page_numbers"].append(block["page_number"])
        else:
            merged.append({
                **block,
                "page_numbers": [block["page_number"]],
            })

    return merged



def reconstruct_page_text(page):
    """Reconstruct clean, structured text from extracted PDF blocks."""

    blocks = page["blocks"]
    classifications = _classify_blocks(blocks)

    reconstructed = []
    index = 0

    while index < len(blocks):
        block = blocks[index]
        block_type = classifications[index]

        if block_type == "decorative":
            index += 1
            continue

        text = _dedupe_lines(block["text"])

        if block_type == "heading":
            if (
                index + 1 < len(blocks)
                and classifications[index + 1] == "paragraph"
                and _is_heading_continuation(blocks[index + 1]["text"])
            ):
                index += 1
                text += " " + blocks[index]["text"].strip()
        # Combine consecutive caption blocks.
        if block_type == "caption":
            while (
                index + 1 < len(blocks)
                and classifications[index + 1] == "caption"
            ):
                index += 1
                next_text = _dedupe_lines(blocks[index]["text"])
                text += " " + next_text

            text = _join_wrapped_lines(text)
            caption_parts = _split_figure_captions(text)

            for caption in caption_parts:
                reconstructed.append({
                    "type": "caption",
                    "text": caption,
                    "page_number": page["page_number"],
                })

            index += 1
            continue

        elif block_type in ("paragraph", "list"):
            text = _join_wrapped_lines(text)

        if text:
            reconstructed.append({
                "type": block_type,
                "text": text,
                "page_number": page["page_number"],
            })

        index += 1

    return reconstructed

def extract_document_blocks(pdf_path):
    """Extract and reconstruct all document blocks."""

    pages = extract_text_by_page(pdf_path)
    all_blocks = []

    for page in pages:
        page_blocks = reconstruct_page_text(page)
        all_blocks.extend(merge_paragraphs(page_blocks))

    return all_blocks

def _split_figure_captions(text):
    """Split text containing multiple figure captions."""

    parts = re.split(
        r"(?=\bFig(?:ure)?\.?\s*\d+\.\d+)",
        text,
        flags=re.IGNORECASE,
    )

    return [part.strip() for part in parts if part.strip()]

def extract_text_by_page(pdf_path):
    """Extract unique PDF pages while preserving original page numbers."""

    try:
        document = pymupdf.open(pdf_path)
    except Exception as error:
        raise ValueError(f"Could not open PDF: {error}") from error

    pages = []
    seen_page_hashes = set()

    with document:
        if document.page_count == 0:
            raise ValueError("PDF contains no pages.")

        repeated_margin_blocks = _find_repeated_margin_blocks(document)

        for page_number, page in enumerate(document, start=1):

            # Skip exact visual duplicates.
            page_hash = _get_page_hash(page)

            if page_hash in seen_page_hashes:
                continue

            seen_page_hashes.add(page_hash)

            blocks = []

            for block in page.get_text("dict")["blocks"]:
                if "lines" not in block:
                    continue

                spans = [
                    span
                    for line in block["lines"]
                    for span in line["spans"]
                    if span["text"].strip()
                ]

                if not spans:
                    continue

                text = "\n".join(
                    "".join(span["text"] for span in line["spans"])
                    for line in block["lines"]
                ).strip()

                if not text:
                    continue

                x0, y0, x1, y1 = block["bbox"]

                if y0 >= page.rect.height * 0.88:
                    normalized = _normalize_margin_text(text)

                    if normalized in repeated_margin_blocks:
                        continue

                blocks.append({
                    "bbox": block["bbox"],
                    "text": text,
                    "spans": spans,
                })

            blocks = _merge_drop_caps(blocks)
            # Arrange blocks approximately by column, then vertical position.
            middle = page.rect.width / 2

            def reading_order(block):
                x0, y0, x1, y1 = block["bbox"]
                column = 0 if x0 < middle - 20 else 1

                return column, round(y0), x0


            blocks.sort(key=reading_order)

            text = "\n".join(block["text"] for block in blocks)
            text = _dedupe_lines(text)

            if text:
                pages.append({
                    "page_number": page_number,
                    "text": text,
                    "blocks": blocks,
                })

    total_characters = sum(len(page["text"]) for page in pages)

    if total_characters < 200:
        raise ValueError(
            "PDF contains insufficient extractable text. "
            "It may be scanned or image-based. OCR is not supported yet."
        )

    return pages
