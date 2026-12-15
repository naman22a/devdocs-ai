from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever

from server.rag.vector_store import get_vector_store

DEFAULT_RETRIEVAL_K = 4


def get_retriever(
    document_ids: list[str] | None = None,
    k: int = DEFAULT_RETRIEVAL_K,
    namespace: str | None = None,
) -> BaseRetriever:
    if k <= 0:
        raise ValueError("k must be greater than zero")

    search_kwargs: dict = {"k": k}

    if document_ids:
        search_kwargs["filter"] = {"document_id": {"$in": document_ids}}

    return get_vector_store(namespace=namespace).as_retriever(
        search_type="similarity",
        search_kwargs=search_kwargs,
    )


def retrieve_documents(
    question: str,
    document_ids: list[str] | None = None,
    k: int = DEFAULT_RETRIEVAL_K,
    namespace: str | None = None,
) -> list[Document]:
    retriever = get_retriever(
        document_ids=document_ids,
        k=k,
        namespace=namespace,
    )
    return retriever.invoke(question)
