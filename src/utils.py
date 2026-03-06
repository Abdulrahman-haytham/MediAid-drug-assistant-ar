import logging
from typing import Iterable


LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def setup_logging(level: int = logging.INFO) -> None:
    root = logging.getLogger()
    if root.handlers:
        root.setLevel(level)
        return
    logging.basicConfig(level=level, format=LOG_FORMAT)


def get_logger(name: str) -> logging.Logger:
    setup_logging()
    return logging.getLogger(name)


def format_citations(documents: Iterable) -> list[str]:
    citations: list[str] = []
    seen: set[tuple] = set()
    for doc in documents or []:
        metadata = getattr(doc, "metadata", None)
        if metadata is None and isinstance(doc, dict):
            metadata = doc.get("metadata")
        metadata = metadata or {}
        source = metadata.get("source", "Unknown source")
        page = metadata.get("page")
        drug_name = metadata.get("drug_name")

        display = source
        if isinstance(page, int):
            display = f"{display} (page {page + 1})"
        if drug_name:
            display = f"{display} - {drug_name}"

        key = (source, page, drug_name)
        if key in seen:
            continue
        seen.add(key)
        citations.append(display)
    return citations
