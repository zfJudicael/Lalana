"""Access to the Chroma vector store."""
from langchain_chroma import Chroma

from app.rag.embeddings import get_embeddings

PERSIST_DIR = "app/data/vectorstore"
COLLECTION = "lalana_laws"


def get_store() -> Chroma:
    return Chroma(
        collection_name=COLLECTION,
        embedding_function=get_embeddings(),
        persist_directory=PERSIST_DIR,
        collection_metadata={"hnsw:space": "cosine"},  # cosine distance
    )