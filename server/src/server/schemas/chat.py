from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=2000,
        description="Question about the uploaded documentation",
    )
    document_ids: list[str] = Field(
        min_length=1,
        description="IDs of documents to search",
    )


class SourceResponse(BaseModel):
    document_id: str
    document_name: str
    page_number: int | None = None
    chunk_index: int | None = None
    content: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceResponse]
