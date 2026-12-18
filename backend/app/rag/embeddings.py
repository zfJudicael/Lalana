from functools import lru_cache

from langchain_huggingface import HuggingFaceEmbeddings

MODEL_NAME = "BAAI/bge-m3"

@lru_cache(maxsize=1)
def get_embeddings() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(
        model_name=MODEL_NAME,
        model_kwargs={"device": "cpu", "local_files_only": True},
        encode_kwargs={"normalize_embeddings": True, "batch_size": 8},
        show_progress=True,
    )