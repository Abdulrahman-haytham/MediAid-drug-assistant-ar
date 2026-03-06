import os

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

from src.config import DB_FAISS_PATH, EMBEDDING_MODEL, INDEX_BATCH_SIZE
from src.utils import get_logger


logger = get_logger(__name__)


def get_embeddings(model_name: str = EMBEDDING_MODEL) -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(model_name=model_name)


def build_faiss_index(
    documents,
    embedding_model_name: str = EMBEDDING_MODEL,
    batch_size: int = INDEX_BATCH_SIZE,
):
    docs = list(documents)
    if not docs:
        raise ValueError("No documents provided to build index.")

    embeddings = get_embeddings(embedding_model_name)
    db = None
    for i in range(0, len(docs), batch_size):
        batch = docs[i : i + batch_size]
        if db is None:
            db = FAISS.from_documents(batch, embeddings)
        else:
            db.add_documents(batch)
        logger.info("Indexed %s/%s chunks", min(i + batch_size, len(docs)), len(docs))
    return db


def save_faiss_index(db, path: str = DB_FAISS_PATH) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    db.save_local(path)
    logger.info("Saved FAISS index to %s", path)


def load_faiss_index(path: str = DB_FAISS_PATH, embedding_model_name: str = EMBEDDING_MODEL):
    if not os.path.exists(path):
        raise FileNotFoundError(f"FAISS index not found at {path}")
    embeddings = get_embeddings(embedding_model_name)
    return FAISS.load_local(path, embeddings, allow_dangerous_deserialization=True)

