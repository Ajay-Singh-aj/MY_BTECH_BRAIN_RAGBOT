"""Central configuration for B.Tech Brain.

Every path and model name lives here. Values can be overridden with
environment variables or a `.env` file in the project root (see `.env.example`).
"""

import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent

try:
    from dotenv import load_dotenv

    load_dotenv(ROOT_DIR / ".env")
except ImportError:  # python-dotenv is optional
    pass


def _path(env_var: str, default: Path) -> Path:
    value = os.getenv(env_var)
    return Path(value).expanduser().resolve() if value else default


# ------------------------------------------------------------------
# Data locations
# ------------------------------------------------------------------

# Folder that holds your source documents (any nested folder structure).
CORPUS_DIR = _path("BTECH_CORPUS_DIR", ROOT_DIR / "corpus")

# Where every generated artifact is written. Safe to delete and rebuild.
PROCESSED_DIR = _path("BTECH_PROCESSED_DIR", ROOT_DIR / "processed")

PROFILE_FILE = PROCESSED_DIR / "document_profile.csv"
INVENTORY_FILE = PROCESSED_DIR / "file_inventory.csv"
PDF_PAGES_FILE = PROCESSED_DIR / "pdf_pages.jsonl"
OCR_DIR = PROCESSED_DIR / "ocr"
CLEAN_DIR = PROCESSED_DIR / "clean"
CHUNKS_DIR = PROCESSED_DIR / "chunks"
EMBEDDINGS_DIR = PROCESSED_DIR / "embeddings"
KEYWORD_DIR = PROCESSED_DIR / "keyword_index"

# ------------------------------------------------------------------
# External tools and models
# ------------------------------------------------------------------

# Full path to the Tesseract executable. Leave unset if `tesseract` is on PATH.
TESSERACT_CMD = os.getenv("TESSERACT_CMD") or None

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


def require_corpus() -> Path:
    """Return CORPUS_DIR, or exit with a helpful message if it does not exist."""
    if not CORPUS_DIR.is_dir():
        raise SystemExit(
            f"Corpus folder not found: {CORPUS_DIR}\n"
            "Put your documents in ./corpus or set BTECH_CORPUS_DIR in .env"
        )
    return CORPUS_DIR
