from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):

    role: Literal["user", "assistant"]

    content: str = Field(
        min_length=1,
        max_length=2000
    )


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

    history: list[ChatMessage] = Field(
        default_factory=list,
        max_length=6
    )

    language: str | None = Field(
        default=None,
        max_length=50
    )

    file_path: str | None = Field(
        default=None,
        max_length=1000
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
    search_query: str
    answer: str
    sources: list[SourceReference]
    response_time: float