from functools import lru_cache

from langchain_core.documents import Document
from langchain_pinecone import PineconeVectorStore

from server.config import settings
from server.rag.embeddings import get_embeddings


@lru_cache
def get_vector_store() -> PineconeVectorStore:
    return PineconeVectorStore(
        index_name=settings.pinecone_index_name,
        embedding=get_embeddings(),
        pinecone_api_key=settings.pinecone_api_key.get_secret_value(),
    )


def add_documents(
    documents: list[Document],
    ids: list[str] | None = None,
) -> list[str]:
    if not documents:
        return []

    return get_vector_store().add_documents(
        documents=documents,
        ids=ids,
    )


def delete_document(document_id: str) -> None:
    get_vector_store().delete(filter={"document_id": {"$eq": document_id}})
