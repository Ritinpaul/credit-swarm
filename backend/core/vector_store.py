"""
ChromaDB vector store setup.
Used by all agents for RAG — storing and retrieving chunks
from annual reports, GST returns, ITRs, news articles, etc.
"""
from functools import lru_cache
import chromadb
from chromadb.config import Settings as ChromaSettings
from loguru import logger
from backend.core.config import settings


@lru_cache(maxsize=1)
def get_chroma_client() -> chromadb.ClientAPI:
    """Return a persistent ChromaDB client (cached)."""
    client = chromadb.PersistentClient(
        path=str(settings.CHROMA_DB_PATH),
        settings=ChromaSettings(anonymized_telemetry=False),
    )
    logger.info(f"ChromaDB ready at: {settings.CHROMA_DB_PATH}")
    return client


def get_collection(name: str | None = None) -> chromadb.Collection:
    """
    Get or create a ChromaDB collection.
    Each analysis session gets its own collection: intelli_credit_{analysis_id}
    If no name provided, uses the default collection.
    """
    client = get_chroma_client()
    col_name = name or settings.CHROMA_COLLECTION_NAME
    collection = client.get_or_create_collection(
        name=col_name,
        metadata={"hnsw:space": "cosine"},
    )
    logger.debug(f"Collection ready: {col_name}")
    return collection


def add_document_chunks(
    collection: chromadb.Collection,
    chunks: list[str],
    metadatas: list[dict],
    ids: list[str],
) -> None:
    """Add a batch of document chunks to a ChromaDB collection."""
    collection.add(
        documents=chunks,
        metadatas=metadatas,
        ids=ids,
    )
    logger.info(f"Indexed {len(chunks)} chunks into ChromaDB")


def similarity_search(
    collection: chromadb.Collection,
    query: str,
    n_results: int = 5,
    where: dict | None = None,
) -> list[dict]:
    """
    Query ChromaDB for the most relevant chunks.
    Returns list of {document, metadata, distance}.
    """
    kwargs = {"query_texts": [query], "n_results": n_results}
    if where:
        kwargs["where"] = where
    results = collection.query(**kwargs)
    hits = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        hits.append({"document": doc, "metadata": meta, "distance": dist})
    return hits
