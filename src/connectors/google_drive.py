
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload


BASE_DIR = Path(__file__).resolve().parent.parent.parent

CREDENTIALS_PATH = BASE_DIR / "credentials.json"
TOKEN_PATH = BASE_DIR / "token.json"

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]


def get_drive_service():
    """Authenticate and return an authorized Google Drive API client."""

    credentials = None

    if TOKEN_PATH.exists():
        credentials = Credentials.from_authorized_user_file(
            str(TOKEN_PATH),
            SCOPES,
        )

    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

    if not credentials or not credentials.valid:
        if not CREDENTIALS_PATH.exists():
            raise FileNotFoundError("credentials.json was not found.")

        flow = InstalledAppFlow.from_client_secrets_file(
            str(CREDENTIALS_PATH),
            SCOPES,
        )

        credentials = flow.run_local_server(port=0)

    TOKEN_PATH.write_text(credentials.to_json(), encoding="utf-8")

    return build("drive", "v3", credentials=credentials)


RESTRICTED_FOLDER_ID = "1k_60bzjiTum1Z3YjcHCrH9kqpnitDawo"


def list_files_in_folder(folder_id, include_restricted=False):
    """Recursively list files inside a Google Drive folder."""

    service = get_drive_service()
    all_files = []

    def walk(current_folder_id):
        page_token = None

        while True:
            results = service.files().list(
                q=f"'{current_folder_id}' in parents and trashed = false",
                pageSize=100,
                pageToken=page_token,
                fields=(
                    "nextPageToken,"
                    "files(id, name, mimeType, parents, modifiedTime)"
                ),
            ).execute()

            for item in results.get("files", []):
                if item["name"].startswith("."):
                    continue

                if item["mimeType"] == "application/vnd.google-apps.folder":
                    if (
                        item["id"] == RESTRICTED_FOLDER_ID
                        and not include_restricted
                    ):
                        continue

                    walk(item["id"])
                else:
                    all_files.append(item)

            page_token = results.get("nextPageToken")

            if not page_token:
                break

    walk(folder_id)

    return all_files


def download_drive_file(file, destination_dir):
    """Download a Drive file, exporting native Google Docs as DOCX."""

    service = get_drive_service()
    destination_dir = Path(destination_dir)
    destination_dir.mkdir(parents=True, exist_ok=True)

    file_id = file["id"]
    mime_type = file["mimeType"]

    if mime_type == "application/vnd.google-apps.document":
        # Export native Google Docs into a format our DOCX loader supports.
        suffix = ".docx"
        request = service.files().export_media(
            fileId=file_id,
            mimeType=(
                "application/vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            ),
        )
    else:
        suffix = Path(file["name"]).suffix

        if not suffix:
            raise ValueError(
                f"Cannot determine file extension: {file['name']}"
            )

        request = service.files().get_media(fileId=file_id)

    destination = destination_dir / f"{file_id}{suffix}"

    with destination.open("wb") as output_file:
        downloader = MediaIoBaseDownload(output_file, request)

        done = False

        while not done:
            _, done = downloader.next_chunk()

    return destination
