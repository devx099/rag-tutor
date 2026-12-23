# RAG Tutor

A local, textbook-based AI tutor built with **Retrieval-Augmented Generation (RAG)**. Upload a PDF chapter, ask questions about its contents, and receive answers grounded in the retrieved textbook passages, with source page references and an optional relevant diagram.

The project uses [Ollama](https://ollama.com/) to run the language and embedding models locally. The application is built with Python, FastAPI, and a lightweight HTML/CSS/JavaScript frontend.

## Demo

[**Watch the full project demonstration (Google Drive)**](https://drive.google.com/file/d/1HOCQRculV3dyyfimZziSQUD5fTQCgL7n/view?usp=sharing)

The video demonstrates the complete workflow, including PDF upload, document processing, conceptual and numerical questions, source page references, and diagram retrieval.

## Features

- **PDF upload:** Upload a chapter directly through the web interface.
- **Page-aware extraction:** Extracts text from PDF pages while preserving page references and document structure.
- **Text chunking:** Splits extracted content into overlapping chunks for retrieval.
- **Semantic search:** Uses embeddings and cosine similarity to find relevant textbook passages.
- **Local answer generation:** Uses an Ollama-hosted language model to generate answers from the retrieved context.
- **Source references:** Returns the textbook page numbers associated with the retrieved passages.
- **Numerical answers:** The answer prompt asks the model to show given values, formulas, substitutions, calculations, and units when solving numerical questions.
- **Diagram retrieval:** Optionally finds a diagram using its description and embedding.
- **Readable responses:** Supports Markdown formatting and rendered mathematical expressions in the browser.

## How it works

```text
                 DOCUMENT INGESTION

 PDF upload
     |
     v
 Text extraction (PyMuPDF)
     |
     v
 Page-aware chunking
     |
     v
 Embeddings (mxbai-embed-large)
     |
     v
 Local vector store

                  QUESTION ANSWERING

 Student question
     |
     v
 Query embedding
     |
     v
 Similarity search
     |
     v
 Relevant textbook chunks
     |
     v
 Answer generation (qwen3.5:9b)
     |
     v
 Answer + source pages + optional diagram
```

The current retrieval configuration is defined in `src/config.py`:

- Chunk size: **140 words**
- Chunk overlap: **30 words**
- Retrieved chunks: **4**
- Text similarity threshold: **0.60**

## Technology stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI, Uvicorn |
| PDF processing | PyMuPDF |
| Embeddings and similarity search | Ollama, NumPy |
| Language model | Ollama |
| Frontend | HTML, CSS, JavaScript |
| Markdown rendering | Marked **15.0.12** |
| HTML sanitization | DOMPurify **3.2.6** |
| Mathematical rendering | KaTeX **0.16.22** |

### Ollama models

These are the exact model tags configured in `src/config.py`:

| Purpose | Model tag |
|---|---|
| Answer generation | `qwen3.5:9b` |
| Text embeddings | `mxbai-embed-large` |

The tags above are the model identifiers used by this project. Ollama downloads the corresponding model versions when you pull them. The Python package versions are pinned separately in `requirements.txt`.

## Requirements

- Python **3.10 or newer** is recommended.
- [Ollama](https://ollama.com/download) installed and running.
- The two Ollama models listed above.
- Git.

The models run locally through Ollama's API at `http://localhost:11434` by default. Model performance depends on your available memory and hardware.

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/devx099/rag-tutor.git
cd rag-tutor
```

### 2. Create and activate a virtual environment

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Python dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Download the Ollama models

Make sure Ollama is running, then open a terminal and run:

```bash
ollama pull qwen3.5:9b
ollama pull mxbai-embed-large
```

You can verify that the models are available with:

```bash
ollama list
```

### 5. Prepare diagram embeddings (optional)

Diagram retrieval uses the descriptions in `data/images/metadata.json` and the corresponding image files in `data/images/`.

If you have supplied the diagram images and metadata, generate their embeddings with:

```bash
python -c "from src.diagram_store import build_diagram_store; build_diagram_store()"
```

This creates `data/images/embeddings.npy`. The generated file is intentionally excluded from Git and can be recreated using the embedding model.

If you do not have diagram assets, you can still use the PDF question-answering workflow; diagram retrieval will not be available until the assets and metadata are added.

## Run the application

From the repository root, with the virtual environment activated and Ollama running:

```bash
uvicorn app:app --reload
```

Open the application in your browser:

<http://127.0.0.1:8000>

### Using the tutor

1. Select a PDF chapter and choose **Upload and process**.
2. Wait for the processing status to indicate that the chapter is ready.
3. Enter a question about the uploaded chapter.
4. Review the generated answer and its source page references. A diagram may also appear when a relevant match is found.

The uploaded PDF is used temporarily during processing and is removed from the server's `data/documents/` directory afterward. The extracted chunks and embeddings are stored locally in `data/vector_store/` so the uploaded chapter can be queried.

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Serves the web interface. |
| `POST` | `/api/chapters/upload` | Uploads and processes a PDF chapter. |
| `POST` | `/api/questions` | Answers a question using a processed chapter. |
| `GET` | `/api/diagrams/{filename}` | Serves an available diagram image. |

FastAPI's interactive API documentation is available at <http://127.0.0.1:8000/docs> while the application is running.

## Project structure

```text
rag-tutor/
├── data/
│   ├── documents/       # Temporary PDF upload location
│   ├── images/          # Diagram images, metadata, generated embeddings
│   └── vector_store/    # Generated text chunks and embeddings
├── demo/                # Project demonstration videos
├── src/
│   ├── answer_generator.py
│   ├── chunker.py
│   ├── config.py
│   ├── diagram_retriever.py
│   ├── diagram_store.py
│   ├── document_processor.py
│   ├── embedding_manager.py
│   ├── ollama_client.py
│   ├── pipeline.py
│   ├── retriever.py
│   └── vector_store.py
├── static/
│   ├── index.html
│   ├── script.js
│   └── style.css
├── tests/
├── app.py
├── requirements.txt
└── README.md
```

### Generated and local files

The following files are generated locally and are not intended to be committed:

- `data/vector_store/` — processed text metadata and embedding arrays.
- `data/images/embeddings.npy` — diagram description embeddings.
- The sample textbook file `data/documents/Sound.pdf` (excluded by `.gitignore`).

A textbook PDF is not included in this repository. Use a PDF that you are permitted to access and process. Before redistributing any textbook-derived diagram images, verify that their licence or source permissions allow public redistribution; otherwise, replace them with images you have permission to use.

## Tests and development checks

The current `tests/` directory contains standalone development scripts rather than a unified `pytest` test suite. Several scripts expect a local file at `data/documents/Sound.pdf`, which is not included in the repository. Some also require Ollama and the configured models to be running.

Run scripts from the repository root. For example:

```bash
python tests/test_pdf_extraction.py
python tests/test_chunker.py
python tests/test_embeddings.py
python tests/test_pipeline.py
python tests/test_answer_generator.py
```

The PDF-dependent scripts require you to place your own test PDF at `data/documents/Sound.pdf`. The embedding and pipeline checks also require the relevant Ollama model(s). The answer-generation check additionally needs a processed text vector store and, when diagram retrieval is enabled, generated diagram embeddings.

## Current limitations

- Answer quality depends on the PDF's text extraction quality, chunking, retrieval results, and the selected language model. Verify important answers and numerical calculations.
- Diagram matching is embedding-based and may occasionally return an unrelated image. This part of the project is still being refined.
- The frontend currently loads Marked, DOMPurify, and KaTeX from the jsDelivr CDN, so an internet connection is needed for those browser libraries to load.
- This is an academic project and does not currently provide user authentication or multi-user access controls.

## Acknowledgements

Built as an academic project to explore document processing, embeddings, semantic retrieval, and locally run language models.
