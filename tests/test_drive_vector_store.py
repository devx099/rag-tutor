
import tempfile
from pathlib import Path

import src.drive_vector_store as store


def make_chunk(file_id, file_name, text, embedding):
    return {
        "text": text,
        "page_numbers": [1],
        "heading": None,
        "block_types": ["paragraph"],
        "file_id": file_id,
        "file_name": file_name,
        "mime_type": "text/plain",
        "embedding": embedding,
    }


def test_drive_vector_store():
    # Use isolated temporary storage for this test.
    with tempfile.TemporaryDirectory() as temp_dir:
        store.INDEX_PATH = Path(temp_dir) / "drive.index"
        store.METADATA_PATH = Path(temp_dir) / "drive_metadata.json"

        # Add two different files.
        store.upsert_drive_chunks([
            make_chunk(
                "file_001", "refund.txt",
                "Refund policy", [1.0, 0.0, 0.0]
            ),
            make_chunk(
                "file_002", "leave.txt",
                "Leave policy", [0.0, 1.0, 0.0]
            ),
        ])

        index, metadata = store.load_drive_store()
        assert index.ntotal == 2

        # Replace file_001 without affecting file_002.
        store.upsert_drive_chunks([
            make_chunk(
                "file_001", "refund.txt",
                "Updated refund policy", [0.0, 0.0, 1.0]
            ),
        ])

        index, metadata = store.load_drive_store()
        assert index.ntotal == 2

        file_ids = [chunk["file_id"] for chunk in metadata]
        assert file_ids.count("file_001") == 1
        assert file_ids.count("file_002") == 1

        assert any(
            chunk["text"] == "Updated refund policy"
            for chunk in metadata
        )

        # Verify retrieval.
        results = store.search_drive_chunks(
            [0.0, 0.0, 1.0], top_k=1
        )
        assert results[0]["file_id"] == "file_001"

        # Delete file_002.
        removed = store.remove_drive_file("file_002")
        assert removed == 1

        index, metadata = store.load_drive_store()
        assert index.ntotal == 1
        assert all(
            chunk["file_id"] != "file_002"
            for chunk in metadata
        )

    print("FAISS storage tests passed!")
    print("Upsert, replacement, retrieval, and deletion verified.")


if __name__ == "__main__":
    test_drive_vector_store()
