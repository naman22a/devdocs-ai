from server.rag.retriever import retrieve_documents


question = "How does FastAPI implement dependency injection?"

documents = retrieve_documents(
    question=question,
    document_ids=["fastapi-guide-test"],
    k=4,
)

print(f"\nRetrieved {len(documents)} documents")

for index, document in enumerate(documents, start=1):
    print(f"\n--- RESULT {index} ---")
    print("Metadata:", document.metadata)
    print("Content:")
    print(document.page_content)
