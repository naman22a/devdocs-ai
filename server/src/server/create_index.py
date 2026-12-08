from pinecone import Pinecone, ServerlessSpec

from server.config import settings

pc = Pinecone(api_key=settings.pinecone_api_key.get_secret_value())

index_name = "devdocs-ai-vectors"

existing_indexes = pc.list_indexes().names()

if index_name not in existing_indexes:
    pc.create_index(
        name=index_name,
        dimension=768,
        metric="cosine",
        spec=ServerlessSpec(
            cloud="aws",
            region="us-east-1",
        ),
    )

    print(f"Created index: {index_name}")
else:
    print(f"Index already exists: {index_name}")
