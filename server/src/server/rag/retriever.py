from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever

from server.rag.vector_store import get_vector_store


def get_retriever(
    document_ids: list[str] | None = None,
    k: int = 4,
) -> BaseRetriever:
    if k <= 0:
        raise ValueError("k must be greater than zero")

    search_kwargs: dict = {"k": k}

    if document_ids:
        search_kwargs["filter"] = {"document_id": {"$in": document_ids}}

    return get_vector_store().as_retriever(
        search_type="similarity",
        search_kwargs=search_kwargs,
    )


def retrieve_documents(
    question: str,
    document_ids: list[str] | None = None,
    k: int = 4,
) -> list[Document]:
    retriever = get_retriever(document_ids=document_ids, k=k)
    return retriever.invoke(question)
