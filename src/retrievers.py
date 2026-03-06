from langchain_community.retrievers import BM25Retriever

try:
    from langchain.retrievers import ContextualCompressionRetriever, EnsembleRetriever
    from langchain.retrievers.document_compressors import FlashrankRerank
except ModuleNotFoundError:
    from langchain_classic.retrievers import ContextualCompressionRetriever, EnsembleRetriever
    from langchain_classic.retrievers.document_compressors import FlashrankRerank

from src.config import BM25_K, DB_FAISS_PATH, FAISS_K, RETRIEVER_WEIGHTS, RERANK_TOP_N
from src.index_store import load_faiss_index
from src.utils import get_logger


logger = get_logger(__name__)


def build_hybrid_retriever(db, bm25_k: int = BM25_K, faiss_k: int = FAISS_K):
    faiss_retriever = db.as_retriever(search_kwargs={"k": faiss_k})
    try:
        docs = list(db.docstore._dict.values())
        if not docs:
            return faiss_retriever
        bm25_retriever = BM25Retriever.from_documents(docs)
        bm25_retriever.k = bm25_k
    except Exception:
        logger.exception("Failed to initialize BM25 retriever. Falling back to FAISS only.")
        return faiss_retriever

    return EnsembleRetriever(
        retrievers=[bm25_retriever, faiss_retriever],
        weights=RETRIEVER_WEIGHTS,
    )


def add_reranker(base_retriever):
    try:
        compressor = FlashrankRerank(top_n=RERANK_TOP_N)
        return ContextualCompressionRetriever(
            base_compressor=compressor,
            base_retriever=base_retriever,
        )
    except Exception:
        logger.exception("Failed to initialize FlashrankRerank. Using base retriever.")
        return base_retriever


def get_retriever(
    db_path: str = DB_FAISS_PATH,
    use_reranker: bool = True,
    bm25_k: int | None = None,
    faiss_k: int | None = None,
):
    db = load_faiss_index(db_path)
    base = build_hybrid_retriever(
        db,
        bm25_k=BM25_K if bm25_k is None else bm25_k,
        faiss_k=FAISS_K if faiss_k is None else faiss_k,
    )
    return add_reranker(base) if use_reranker else base
