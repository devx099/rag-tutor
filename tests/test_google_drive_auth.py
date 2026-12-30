
from src.connectors.google_drive import list_files_in_folder
from src.drive_pipeline import process_drive_file


DRIVE_UPLOAD_FOLDER_ID = "1LfvQLL9MxQ2WQBM6xkoi5xSuTF9M_aFZ"


def run_drive_pipeline_check():
    files = list_files_in_folder(DRIVE_UPLOAD_FOLDER_ID)

    test_names = {
        "SOP-SEC-014.txt",
        "Compliance_Policy",
        "Employee_Handbook.pdf",
    }

    for file in files:
        if file["name"] not in test_names:
            continue

        result = process_drive_file(file)

        print(f"\n===== {result['file_name']} =====")
        print(f"Drive ID: {result['file_id']}")
        print(f"Blocks: {result['total_blocks']}")
        print(f"Chunks: {result['total_chunks']}")
        print(f"Modified: {result['chunks'][0]['modified_time']}")
        print(f"Embedding dimensions: {len(result['chunks'][0]['embedding'])}")


if __name__ == "__main__":
    run_drive_pipeline_check()
