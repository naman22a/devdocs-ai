from pathlib import Path

import pymupdf
from langchain_core.documents import Document

SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md"}


def load_document(file_path: str | Path, document_id: str) -> list[Document]:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {path.suffix}")

    documents: list[Document] = []

    if path.suffix.lower() == ".pdf":
        with pymupdf.open(path) as pdf:
            for page_number, page in enumerate(pdf, start=1):
                text = page.get_text("text").strip()

                if not text:
                    continue

                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            "document_id": document_id,
                            "document_name": path.name,
                            "source": str(path),
                            "page_number": page_number,
                        },
                    )
                )
    else:
        text = path.read_text(encoding="utf-8").strip()

        if text:
            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "document_id": document_id,
                        "document_name": path.name,
                        "source": str(path),
                        "page_number": 1,
                    },
                )
            )

    return documents
