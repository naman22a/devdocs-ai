from functools import lru_cache

from langchain_google_genai import GoogleGenerativeAIEmbeddings

from server.config import settings


@lru_cache
def get_embeddings() -> GoogleGenerativeAIEmbeddings:
    model = settings.google_embedding_model

    if not model.startswith("models/"):
        model = f"models/{model}"

    return GoogleGenerativeAIEmbeddings(
        model=model,
        google_api_key=settings.google_api_key.get_secret_value(),
        output_dimensionality=768,
    )
