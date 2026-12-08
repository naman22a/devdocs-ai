from pathlib import Path
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from server.config import settings
from server.models.document import Document
from server.rag.ingestion import ingest_document
from server.rag.vector_store import delete_document as delete_vectors

SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md"}


def upload_document(
    db: Session,
    filename: str,
    content: bytes,
    content_type: str | None,
) -> Document:

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError("Only PDF, TXT and Markdown files are supported.")

    if not content:
        raise ValueError("Uploaded file is empty.")

    document_id = str(uuid4())

    upload_dir = settings.upload_dir
    upload_dir.mkdir(parents=True, exist_ok=True)

    file_path = upload_dir / f"{document_id}{extension}"

    file_path.write_bytes(content)

    document = Document(
        id=document_id,
        filename=Path(filename).name,
        file_path=str(file_path),
        content_type=content_type,
        file_size=len(content),
        status="processing",
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    try:
        ingest_document(
            file_path=file_path,
            document_id=document_id,
        )

        document.status = "completed"
        db.commit()
        db.refresh(document)

    except Exception as exc:
        document.status = "failed"
        document.error_message = str(exc)
        db.commit()
        db.refresh(document)

    return document


def get_documents(db: Session) -> list[Document]:
    statement = select(Document).order_by(Document.created_at.desc())
    return list(db.scalars(statement).all())


def get_document(db: Session, document_id: str) -> Document | None:
    return db.get(Document, document_id)


def remove_document(db: Session, document_id: str) -> bool:
    document = db.get(Document, document_id)

    if document is None:
        return False

    # Delete vectors before removing the database record.
    delete_vectors(document_id)

    file_path = Path(document.file_path)

    if file_path.exists():
        file_path.unlink()

    db.delete(document)
    db.commit()

    return True
