from src.drive_sync import sync_drive
from src.drive_answer_generator import generate_drive_answer

from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel

from src.config import DOCUMENTS_DIR
from src.pipeline import process_document
from src.answer_generator import generate_answer

import json

from fastapi.responses import FileResponse
from src.config import IMAGES_DIR

from fastapi.staticfiles import StaticFiles
from pathlib import Path

app = FastAPI(
    title="RAG Tutor API",
    description="A textbook-based AI science tutor.",
    version="1.0.0",
)

STATIC_DIR = Path(__file__).resolve().parent / "static"


class QuestionRequest(BaseModel):
    question: str
    topic_id: str = "sound"

class DriveQuestionRequest(BaseModel):
    question: str

@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/api/chapters/upload")
async def upload_chapter(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported.",
        )

    topic_id = uuid4().hex

    pdf_path = DOCUMENTS_DIR / f"{topic_id}.pdf"

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty.",
        )

    DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)

    try:
        with open(pdf_path, "wb") as pdf_file:
            pdf_file.write(content)

        result = process_document(pdf_path, topic_id)

        return {
            "message": "Chapter processed successfully.",
            **result,
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )

    finally:
        if pdf_path.exists():
            pdf_path.unlink()


@app.post("/api/questions")
def ask_question(request: QuestionRequest):
    try:
        result = generate_answer(
            request.question,
            request.topic_id,
        )

        diagram = result["diagram"]

        return {
            "answer": result["answer"],
            "sources": result["sources"],
            "diagram": (
                {
                    "filename": diagram["filename"],
                    "url": f"/api/diagrams/{diagram['filename']}",
                }
                if diagram else None
            ),
        }

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Chapter not found. Upload and process it first.",
        )


@app.get("/api/diagrams/{filename}")
def get_diagram(filename: str):
    metadata_path = IMAGES_DIR / "metadata.json"

    with open(metadata_path) as file:
        diagrams = json.load(file)

    allowed_files = {
        diagram["filename"]
        for diagram in diagrams
    }

    if filename not in allowed_files:
        raise HTTPException(
            status_code=404,
            detail="Diagram not found.",
        )

    image_path = IMAGES_DIR / filename

    if not image_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Diagram file is missing.",
        )

    return FileResponse(image_path)

@app.post("/sync-drive")
def sync_google_drive():
    try:
        result = sync_drive()

        return {
            "message": "Google Drive synchronization completed.",
            **result,
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


@app.post("/ask")
def ask_drive_question(request: DriveQuestionRequest):
    try:
        result = generate_drive_answer(request.question)

        return {
            "answer": result["answer"],
            "sources": result["sources"],
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )

app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static",
)