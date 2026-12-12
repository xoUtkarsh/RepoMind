from pydantic import BaseModel, Field


class ChatRequest(BaseModel):

    collection_id: str = Field(
        min_length=1,
        max_length=100
    )

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=10
    )


class SourceReference(BaseModel):

    reference: int

    file_path: str

    language: str

    start_line: int

    end_line: int

    github_url: str


class ChatResponse(BaseModel):

    question: str

    answer: str

    sources: list[SourceReference]

    response_time: float