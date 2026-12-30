# RAG Tutor

A locally running AI-powered document tutor built using **Retrieval-Augmented Generation (RAG)**.

RAG Tutor allows users to upload textbook PDFs or connect a Google Drive folder, ask natural-language questions about their documents, and receive context-grounded answers with source references.

The project uses [Ollama](https://ollama.com/) for locally running language and embedding models, [FastAPI](https://fastapi.tiangolo.com/) for the backend, and a lightweight HTML, CSS, and JavaScript frontend.

## Demo

**[Watch all project demonstrations (Google Drive)](https://drive.google.com/drive/folders/1wwC4g7fJ2QWv13fQmOUKZLli3EZmE3QO?usp=sharing)**

The demonstration folder contains videos covering the application's document ingestion, retrieval, question-answering, and Google Drive synchronization workflows.

## Features

### 1. Textbook PDF RAG

- **PDF Upload:** Upload textbook chapters directly through the web interface.
- **Document Processing:** Extracts text while preserving page references and document structure.
- **Page-aware Chunking:** Splits extracted content into overlapping chunks.
- **Semantic Retrieval:** Uses embeddings and similarity search to retrieve relevant passages.
- **Context-grounded Answers:** Generates answers using retrieved textbook content.
- **Source References:** Displays the page numbers associated with retrieved passages.
- **Numerical Problem Solving:** Supports step-by-step explanations with formulas, substitutions, calculations, and units.
- **Diagram Retrieval:** Retrieves potentially relevant textbook diagrams using semantic similarity.
- **Readable Responses:** Supports Markdown formatting and mathematical expressions.

### 2. Google Drive RAG

- **Google Drive Integration:** Connects to Google Drive through OAuth 2.0 authentication.
- **Recursive Folder Synchronization:** Discovers documents inside the configured folder and its subfolders.
- **Multiple Document Formats:** Supports PDF, TXT, DOCX, and native Google Docs.
- **Document Extraction:** Extracts content and metadata from supported documents.
- **FAISS Vector Store:** Stores document embeddings for efficient similarity search.
- **Incremental Synchronization:** Detects new, modified, renamed, and deleted documents.
- **Duplicate Avoidance:** Skips documents that have not changed since the previous synchronization.
- **Source Attribution:** Includes document names and page references in generated answers.
- **Document Filtering:** Skips unsupported, empty, encrypted, corrupt, or insufficiently extractable documents.

## How It Works

### Textbook PDF Workflow

```text
          PDF UPLOAD
               |
               v
       Text Extraction
          (PyMuPDF)
               |
               v
       Page-aware Chunking
               |
               v
       Embedding Generation
            (Ollama)
               |
               v
        Vector Storage
               |
               v
          User Query
               |
               v
         Query Embedding
               |
               v
        Similarity Search
               |
               v
      Relevant Text Chunks
               |
               v
       Answer Generation
               |
               v
     Answer + Page References
        + Optional Diagram
```

### Google Drive Workflow

```text
         GOOGLE DRIVE
               |
               v
      OAuth Authentication
               |
               v
       Recursive File Listing
               |
               v
       Change Detection
               |
               v
      Document Download/Export
               |
               v
       Text Extraction
    (PDF / TXT / DOCX / Docs)
               |
               v
        Text Chunking
               |
               v
      Embedding Generation
               |
               v
        FAISS Vector Store
               |
               v
          User Query
               |
               v
       Semantic Retrieval
               |
               v
       Answer Generation
               |
               v
     Answer + Source References
```

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Backend | FastAPI, Uvicorn |
| Frontend | HTML, CSS, JavaScript |
| Language Model | Ollama |
| Embeddings | Ollama |
| Text Vector Search | FAISS |
| Numerical Processing | NumPy |
| PDF Processing | PyMuPDF |
| Word Document Processing | python-docx |
| Google Drive Integration | Google Drive API v3 |
| Authentication | Google OAuth 2.0 |
| Markdown Rendering | Marked.js |
| HTML Sanitization | DOMPurify |
| Mathematical Rendering | KaTeX |

### Ollama Models

The project currently uses:

| Purpose | Model |
|---|---|
| Answer Generation | `qwen3.5:9b` |
| Text Embeddings | `mxbai-embed-large` |

The model configuration is defined in `src/config.py`.

## Requirements

- Python 3.10 or newer.
- [Ollama](https://ollama.com/) installed and running.
- Git.
- Google Cloud project with the Google Drive API enabled (required for Google Drive functionality).
- Google OAuth Desktop application credentials (required for Google Drive functionality).

## Setup

### 1. Clone the Repository

```bash
git clone https://github.com/devx099/rag-tutor.git
cd rag-tutor
```

### 2. Create a Virtual Environment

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

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Set Up Ollama

Install Ollama and make sure it is running.

Pull the required models:

```bash
ollama pull qwen3.5:9b
ollama pull mxbai-embed-large
```

Verify that the models are available:

```bash
ollama list
```

The application uses Ollama's local API at `http://localhost:11434` by default.

### 5. Configure Google Drive (Optional)

Google Drive functionality requires OAuth 2.0 credentials.

1. Open the [Google Cloud Console](https://console.cloud.google.com/).
2. Create or select a Google Cloud project.
3. Enable the **Google Drive API**.
4. Configure the OAuth consent screen and add your Google account as a test user if the application is in testing mode.
5. Create an OAuth client ID with the **Desktop app** application type.
6. Download the client credentials JSON file.
7. Rename it to `credentials.json` and place it in the repository root.

The application requests read-only Google Drive access.

On the first synchronization, a browser window opens for Google authentication. After successful authorization, the application creates `token.json` to store the authentication token for subsequent sessions.

**Important:** Never commit `credentials.json` or `token.json` to GitHub. They contain sensitive authentication information.

The Google Drive folder to synchronize is configured in `src/drive_sync.py`. Add your documents to that configured folder before running synchronization.

### 6. Prepare Diagram Embeddings (Optional)

Diagram retrieval uses the image descriptions and metadata stored under `data/images/`.

If the diagram images and metadata are available, generate their embeddings using:

```bash
python -c "from src.diagram_store import build_diagram_store; build_diagram_store()"
```

This generates the local diagram embedding store.

## Running the Application

With the virtual environment activated and Ollama running:

```bash
uvicorn app:app --reload
```

Open the application:

**http://127.0.0.1:8000**

FastAPI's interactive API documentation is available at:

**http://127.0.0.1:8000/docs**

## Using the Application

### Textbook PDF Tutor

1. Select a PDF chapter.
2. Upload and process the document.
3. Wait for processing to complete.
4. Enter a question about the chapter.
5. Review the generated answer, source page references, and any relevant retrieved diagram.

### Google Drive Knowledge Base

1. Complete the Google Drive OAuth setup.
2. Place supported documents in the configured Google Drive folder.
3. Open the application.
4. Click **Sync Google Drive**.
5. Wait for synchronization to complete.
6. Ask questions about the synchronized documents.
7. Review the generated answers and their source references.

Synchronization can be repeated whenever documents are added, modified, renamed, or deleted from the configured folder.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Serves the web interface. |
| `POST` | `/api/chapters/upload` | Uploads and processes a textbook PDF. |
| `POST` | `/api/questions` | Answers questions using the textbook vector store. |
| `GET` | `/api/diagrams/{filename}` | Serves an available diagram. |
| `POST` | `/sync-drive` | Synchronizes documents from Google Drive. |
| `POST` | `/ask` | Answers questions using the Google Drive knowledge base. |

## Project Structure

```text
rag-tutor/
├── data/
│   ├── documents/          # Temporary PDF upload location
│   ├── images/             # Diagram assets and metadata
│   ├── drive_cache/        # Cached Google Drive documents
│   └── vector_store/       # Generated local vector stores
│
├── src/
│   ├── connectors/
│   │   └── google_drive.py # Google Drive API integration
│   ├── answer_generator.py
│   ├── chunker.py
│   ├── config.py
│   ├── document_processor.py
│   ├── document_loaders.py
│   ├── embedding_manager.py
│   ├── pipeline.py
│   ├── retriever.py
│   ├── vector_store.py
│   ├── drive_pipeline.py
│   ├── drive_retriever.py
│   ├── drive_sync.py
│   ├── drive_vector_store.py
│   └── drive_answer_generator.py
│
├── static/
│   ├── index.html
│   ├── script.js
│   └── style.css
│
├── tests/
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Tests and Development

The repository contains document-loader tests and development scripts for validating document extraction, processing, retrieval, and vector-store operations.

Some checks require local documents, a configured Google Drive account, or Ollama with the required models running.

Run the relevant tests from the repository root with the virtual environment activated.

## Limitations

- Answer quality depends on document extraction, chunking, retrieval quality, and the selected language model.
- Scanned or image-based PDFs are not currently supported through OCR.
- Corrupt, encrypted, empty, and unsupported documents are skipped during Google Drive synchronization.
- Retrieval may occasionally include irrelevant passages; generated answers should be verified for important information.
- Diagram retrieval is embedding-based and may occasionally return an unrelated image.
- The frontend loads Markdown, sanitization, and mathematical rendering libraries from a CDN, so an internet connection is required for those libraries.
- Google Drive authentication requires a Google Cloud OAuth configuration.
- The application does not currently provide multi-user authentication or access controls.

## Acknowledgements

Built as an academic project to explore document processing, local language models, embeddings, semantic search, and Retrieval-Augmented Generation.
