from pathlib import Path

from langchain_core.documents import Document

from server.rag.loader import load_document
from server.rag.splitter import split_documents
from server.rag.vector_store import add_documents


def ingest_document(
    file_path: str | Path,
    document_id: str,
    namespace: str | None = None,
) -> dict:
    # 1. Load the document
    documents = load_document(file_path, document_id)

    if not documents:
        raise ValueError("No text could be extracted from the document.")

    # 2. Split into smaller chunks
    chunks = split_documents(documents)

    if not chunks:
        raise ValueError("Document produced no chunks.")

    # 3. Generate unique IDs for the chunks
    chunk_ids = [f"{document_id}-{index}" for index in range(len(chunks))]

    # 4. Store chunks and embeddings in Pinecone
    inserted_ids = add_documents(chunks, ids=chunk_ids, namespace=namespace)

    return {
        "document_id": document_id,
        "pages": len(documents),
        "chunks": len(chunks),
        "inserted_vectors": len(inserted_ids),
    }
