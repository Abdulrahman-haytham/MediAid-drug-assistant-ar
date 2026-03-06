import json
import os
from typing import Iterable

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import CHUNK_OVERLAP, CHUNK_SIZE, DATA_FOLDER
from src.utils import get_logger


logger = get_logger(__name__)


def load_data(data_folder: str = DATA_FOLDER) -> list[Document]:
    docs: list[Document] = []
    if not os.path.isdir(data_folder):
        logger.warning("Data folder does not exist: %s", data_folder)
        return docs

    for filename in os.listdir(data_folder):
        file_path = os.path.join(data_folder, filename)
        if filename.lower().endswith(".pdf"):
            logger.info("Loading PDF: %s", filename)
            try:
                docs.extend(PyPDFLoader(file_path).load())
            except Exception:
                logger.exception("Failed to load PDF: %s", filename)
        elif filename.lower().endswith(".json"):
            logger.info("Loading JSON: %s", filename)
            docs.extend(_load_drug_json(file_path, filename))
    return docs


def _load_drug_json(file_path: str, source_filename: str) -> list[Document]:
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        logger.exception("Failed to load JSON: %s", source_filename)
        return []

    items: list[dict] = []
    if isinstance(data, list):
        items = [x for x in data if isinstance(x, dict)]
    elif isinstance(data, dict):
        items = [data]

    docs: list[Document] = []
    for item in items:
        doc = process_drug_item(item, source_filename)
        if doc:
            docs.append(doc)
    return docs


def process_drug_item(item: dict, source_filename: str) -> Document | None:
    try:
        name = item.get("tradeName", "Unknown Drug")
        scientific = item.get("composition", "")
        manufacturer = item.get("manufacturer", "")
        form = item.get("form", "")
        strength = item.get("strength", "")
        med_info = item.get("medicalInfo") or {}
        if not isinstance(med_info, dict):
            med_info = {}

        text_content = (
            f"Trade Name: {name}\n"
            f"Composition: {scientific}\n"
            f"Manufacturer: {manufacturer}\n"
            f"Form: {form}\n"
            f"Strength: {strength}\n\n"
            f"Indications: {med_info.get('indications', 'Not Available')}\n"
            f"Dosage: {med_info.get('dosage', 'Not Available')}\n"
            f"Warnings: {med_info.get('warnings', 'Not Available')}\n"
            f"Contraindications: {med_info.get('contraindications', 'Not Available')}\n"
            f"Side Effects: {med_info.get('sideEffects', 'Not Available')}\n"
            f"Pregnancy/Lactation: {med_info.get('pregnancy', 'Not Available')}\n"
        )

        return Document(
            page_content=text_content,
            metadata={
                "source": source_filename,
                "drug_name": name,
                "scientific_name": scientific,
                "manufacturer": manufacturer,
                "form": form,
            },
        )
    except Exception:
        logger.exception("Failed to process drug item from %s", source_filename)
        return None


def chunk_documents(
    docs: Iterable[Document],
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    return splitter.split_documents(list(docs))
