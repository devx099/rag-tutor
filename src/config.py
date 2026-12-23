from pathlib import Path

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

DOCUMENTS_DIR = DATA_DIR / "documents"
IMAGES_DIR = DATA_DIR / "images"
VECTOR_STORE_DIR = DATA_DIR / "vector_store"

# Ollama configuration
OLLAMA_BASE_URL = "http://localhost:11434"

CHAT_MODEL = "qwen3.5:9b"
EMBEDDING_MODEL = "mxbai-embed-large"

# RAG configuration
# Chunking configuration (measured in words)
CHUNK_SIZE = 140
CHUNK_OVERLAP = 30
TOP_K = 4

SIMILARITY_THRESHOLD = 0.60

