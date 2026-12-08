from server.rag.chain import ask_question

result = ask_question(question="What is dependency injection in FastAPI?")

print("\nANSWER:")
print(result["answer"])

print("\nSOURCES:")

for source in result["sources"]:
    print(
        source["document_name"],
        "Page:",
        source["page_number"],
    )
