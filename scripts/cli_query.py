import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.chains import build_rag_chain
from src.config import CLI_RETRIEVER_K
from src.retrievers import get_retriever
from src.utils import format_citations


def main():
    retriever = get_retriever(use_reranker=True, bm25_k=CLI_RETRIEVER_K, faiss_k=CLI_RETRIEVER_K)
    chain = build_rag_chain(retriever)
    user_query = input("اكتب سؤالك هنا: ").strip()
    if not user_query:
        print("No query provided.")
        return

    response = chain.invoke({"input": user_query, "chat_history": []})
    print("\nالإجابة:\n")
    print(response.get("answer", ""))

    citations = format_citations(response.get("context", []))
    if citations:
        print("\nالمصادر:")
        for c in citations:
            print(f"- {c}")


if __name__ == "__main__":
    main()
