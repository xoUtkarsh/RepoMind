from pydantic import BaseModel, Field


class RepositoryIndexRequest(BaseModel):

    repo_url: str = Field(
        min_length=10,
        max_length=500,
        examples=[
            "https://github.com/xoUtkarsh/"
            "E-commerce-Microservices.git"
        ]
    )


class RepositoryResponse(BaseModel):

    collection_id: str

    repo_url: str

    repo_name: str

    commit_sha: str

    total_files: int

    total_chunks: int

    status: str = "indexed"