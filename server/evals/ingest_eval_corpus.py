"""Ingest only data/docs Markdown files into the dedicated evaluation namespace."""

import hashlib
from pathlib import Path

from server.config import settings
from server.rag.loader import load_document
from server.rag.splitter import split_documents
from server.rag.vector_store import add_documents

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = PROJECT_ROOT / "data/docs"


def stable_document_id(filename: str) -> str:
    digest = hashlib.sha256(filename.encode("utf-8")).hexdigest()[:16]
    return f"eval-{digest}"


def main() -> None:
    files = sorted(DOCS_DIR.glob("*.md"))
    if not files:
        raise RuntimeError(f"No Markdown documents found in {DOCS_DIR}")

    namespace = settings.pinecone_eval_namespace
    print(
        f"Ingesting {len(files)} Markdown files into Pinecone index "
        f"{settings.pinecone_index_name!r}, namespace {namespace!r}"
    )

    total_chunks = 0
    for path in files:
        document_id = stable_document_id(path.name)
        documents = load_document(path, document_id=document_id)
        chunks = split_documents(documents)
        if not chunks:
            print(f"Skipping {path.name}: loader produced no chunks")
            continue

        ids = [f"{document_id}-{chunk.metadata['chunk_index']}" for chunk in chunks]
        stored_ids = add_documents(chunks, ids=ids, namespace=namespace)
        total_chunks += len(stored_ids)
        print(f"{path.name}: upserted {len(stored_ids)} chunks")

    print(f"Upserted {total_chunks} chunks across {len(files)} documents")
    print("Stable vector IDs make reruns idempotent; no vectors were deleted.")


if __name__ == "__main__":
    main()
