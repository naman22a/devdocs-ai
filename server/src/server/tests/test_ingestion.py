from pathlib import Path

from server.rag.ingestion import ingest_document


PROJECT_ROOT = Path(__file__).resolve().parents[2]

document_path = PROJECT_ROOT / "data" / "test_docs" / "fastapi_guide.md"

result = ingest_document(
    file_path=document_path,
    document_id="fastapi-guide-test",
)

print("\nINGESTION RESULT")
print("----------------")
for key, value in result.items():
    print(f"{key}: {value}")
