from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_ollama import ChatOllama

from server.config import settings
from server.rag.prompts import RAG_PROMPT
from server.rag.retriever import retrieve_documents


def get_llm():
    if settings.model_provider == "google":
        return ChatGoogleGenerativeAI(
            model=settings.google_model,
            google_api_key=settings.google_api_key.get_secret_value(),
            temperature=0,
        )

    elif settings.model_provider == "ollama":
        return ChatOllama(
            base_url=settings.ollama_base_url,
            model=settings.ollama_model,
            temperature=0,
        )
    else:
        return None


def format_documents(documents) -> str:
    formatted = []

    for document in documents:
        metadata = document.metadata

        source = metadata.get("document_name", "Unknown document")
        page = metadata.get("page_number", "Unknown")

        formatted.append(
            f"""
Source: {source}
Page: {page}

Content:
{document.page_content}
"""
        )

    return "\n\n---\n\n".join(formatted)


def build_rag_chain():
    return RAG_PROMPT | get_llm() | StrOutputParser()


def ask_question(
    question: str,
    document_ids: list[str] | None = None,
    k: int = 4,
) -> dict:
    source_documents = retrieve_documents(
        question=question,
        document_ids=document_ids,
        k=k,
    )

    if not source_documents:
        return {
            "answer": "I couldn't find relevant information in the uploaded documentation.",
            "sources": [],
        }

    chain = build_rag_chain()

    answer = chain.invoke(
        {
            "question": question,
            "context": format_documents(source_documents),
        }
    )

    return {
        "answer": answer,
        "sources": [
            {
                "document_id": doc.metadata.get("document_id"),
                "document_name": doc.metadata.get("document_name"),
                "page_number": doc.metadata.get("page_number"),
                "chunk_index": doc.metadata.get("chunk_index"),
                "content": doc.page_content,
            }
            for doc in source_documents
        ],
    }
