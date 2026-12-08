from sqlalchemy import select
from sqlalchemy.orm import Session

from server.models.document import Document
from server.rag.chain import ask_question


def chat(
    db: Session,
    question: str,
    document_ids: list[str],
) -> dict:

    # Remove duplicate IDs while preserving order.
    document_ids = list(dict.fromkeys(document_ids))

    # Verify that every requested document exists.
    statement = select(Document).where(Document.id.in_(document_ids))
    documents = list(db.scalars(statement).all())

    found_ids = {document.id for document in documents}
    missing_ids = set(document_ids) - found_ids

    if missing_ids:
        raise ValueError(f"Documents not found: {', '.join(sorted(missing_ids))}")

    # Only allow completed documents to be queried.
    incomplete_documents = [
        document.filename for document in documents if document.status != "completed"
    ]

    if incomplete_documents:
        raise ValueError(
            "These documents are not ready: " + ", ".join(incomplete_documents)
        )

    # Run the existing RAG pipeline.
    result = ask_question(
        question=question,
        document_ids=document_ids,
    )

    return {
        "answer": result["answer"],
        "sources": result["sources"],
    }
