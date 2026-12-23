from src.document_processor import extract_text_by_page
from src.chunker import chunk_pages


def main():
    pdf_path = "data/documents/Sound.pdf"

    pages = extract_text_by_page(pdf_path)
    chunks = chunk_pages(pages)

    print("Original PDF pages:", len(pages))
    print("Pages processed:", len(pages) - 1)
    print("Total chunks:", len(chunks))

    processed_pages = sorted({
        chunk["page_number"] for chunk in chunks
    })

    print("\nPages represented in chunks:")
    print(processed_pages)

    print("\nFirst five chunks:")

    for chunk in chunks[:5]:
        print(
            f"\nPage {chunk['page_number']}, "
            f"Chunk {chunk['chunk_index']}"
        )

        print("Word count:", len(chunk["text"].split()))
        print("Text preview:", chunk["text"][:200])


if __name__ == "__main__":
    main()

