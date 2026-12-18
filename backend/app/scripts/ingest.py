"""Load all chunk files into the vector store.

Usage (from the project root): python -m app.scripts.ingest
Running it again rebuilds the store from scratch, so it is safe to repeat.
"""
import json
from pathlib import Path

from langchain_core.documents import Document

from app.rag.store import get_store

CHUNKS_DIR = Path("app/data/chunks")


def load_documents() -> tuple[list[Document], list[str]]:
    documents: list[Document] = []
    ids: list[str] = []

    for file in sorted(CHUNKS_DIR.glob("*.json")):
        chunks = json.loads(file.read_text(encoding="utf-8"))
        for i, chunk in enumerate(chunks):
            # Chroma does not accept None values in metadata
            metadata = {k: v for k, v in chunk["metadata"].items() if v is not None}
            metadata["source_file"] = file.name
            documents.append(Document(page_content=chunk["text"], metadata=metadata))
            ids.append(f"{file.stem}-{i}")

    return documents, ids


def main() -> None:
    documents, ids = load_documents()
    if not documents:
        raise SystemExit(f"No chunk file found in {CHUNKS_DIR}")

    store = get_store()
    store.reset_collection()  # start clean to avoid duplicates
    store.add_documents(documents, ids=ids)
    print(f"Indexed {len(documents)} chunks.")


if __name__ == "__main__":
    main()