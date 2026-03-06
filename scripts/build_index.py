import sys
import os

# Force UTF-8 encoding for stdout/stderr to avoid UnicodeEncodeError on Windows
if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr.encoding.lower() != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8')

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.ingestion import chunk_documents, load_data
from src.index_store import build_faiss_index, save_faiss_index
from src.utils import get_logger, setup_logging


def main():
    setup_logging()
    logger = get_logger(__name__)
    logger.info("Starting index build")

    docs = load_data()
    logger.info("Loaded %s source documents", len(docs))
    if not docs:
        logger.error("No documents found in data folder")
        return

    chunks = chunk_documents(docs)
    logger.info("Created %s chunks", len(chunks))

    db = build_faiss_index(chunks)
    save_faiss_index(db)
    logger.info("Index build completed")


if __name__ == "__main__":
    main()

