
from src.connectors.google_drive import list_files_in_folder
from src.drive_pipeline import process_drive_file
from src.drive_vector_store import (
    INDEX_PATH,
    METADATA_PATH,
    load_drive_store,
    upsert_drive_chunks,
    remove_drive_file,
    update_drive_file_metadata,
)


DRIVE_UPLOAD_FOLDER_ID = "1LfvQLL9MxQ2WQBM6xkoi5xSuTF9M_aFZ"

SUPPORTED_MIME_TYPES = {
    "application/pdf",
    "text/plain",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/vnd.google-apps.document",
}


def sync_drive():
    """Synchronize eligible Google Drive documents with the FAISS store."""

    # List everything first. If listing fails, abort without modifying FAISS.
    files = list_files_in_folder(DRIVE_UPLOAD_FOLDER_ID)

    current_files = {file["id"]: file for file in files}

    if INDEX_PATH.exists() != METADATA_PATH.exists():
        raise ValueError("Incomplete Drive vector store.")

    if INDEX_PATH.exists():
        _, existing_metadata = load_drive_store()
    else:
        existing_metadata = []

    existing_files = {}

    for chunk in existing_metadata:
        existing_files[chunk["file_id"]] = chunk

    new_chunks = []
    indexed = []
    skipped = []
    unchanged = []
    updated_metadata = []
    removed = []

    # Process current Drive documents.
    for file_id, file in current_files.items():
        file_name = file["name"]
        mime_type = file["mimeType"]
        modified_time = file.get("modifiedTime")

        if mime_type not in SUPPORTED_MIME_TYPES:
            skipped.append({
                "file_id": file_id,
                "file_name": file_name,
                "reason": "Unsupported file type.",
            })

            # Remove it if it was previously indexed.
            if file_id in existing_files:
                removed_count = remove_drive_file(file_id)
                removed.append({
                    "file_id": file_id,
                    "file_name": file_name,
                    "chunks_removed": removed_count,
                })

            continue

        previous = existing_files.get(file_id)

        if previous:
            same_content_version = (
                previous.get("modified_time") == modified_time
            )

            if same_content_version:
                if previous["file_name"] != file_name:
                    update_drive_file_metadata(
                        file_id,
                        file_name,
                        mime_type,
                        modified_time,
                    )

                    updated_metadata.append(file_name)
                else:
                    unchanged.append(file_name)

                continue

        # New or modified document.
        try:
            result = process_drive_file(file)

            new_chunks.extend(result["chunks"])

            indexed.append({
                "file_id": file_id,
                "file_name": file_name,
                "chunks": result["total_chunks"],
            })

        except Exception as error:
            skipped.append({
                "file_id": file_id,
                "file_name": file_name,
                "reason": str(error),
            })

    # Save all successfully processed documents together.
    if new_chunks:
        upsert_drive_chunks(new_chunks)

    # Remove files that no longer exist anywhere in the sync folder.
    deleted_ids = set(existing_files) - set(current_files)

    for file_id in deleted_ids:
        removed_count = remove_drive_file(file_id)

        removed.append({
            "file_id": file_id,
            "file_name": existing_files[file_id]["file_name"],
            "chunks_removed": removed_count,
        })

    return {
        "total_drive_files": len(files),
        "indexed": indexed,
        "unchanged": unchanged,
        "metadata_updated": updated_metadata,
        "skipped": skipped,
        "removed": removed,
        "total_new_chunks": len(new_chunks),
    }
