from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.app.api.chat import router


class MockRepositoryService:

    def chat(
        self,
        collection_id,
        question,
        top_k,
        history,
        language,
        file_path
    ):

        if collection_id != "repo-test":
            raise LookupError("Indexed repository not found")

        if not question.strip():
            raise ValueError("Question cannot be empty")

        return {
            "question": question,
            "search_query": question,
            "answer": "RepoMind uses a RAG pipeline.",
            "sources": [],
            "response_time": 0.01
        }


app = FastAPI()

app.include_router(router)

app.state.repository_service = MockRepositoryService()

client = TestClient(app)


def test_valid_chat_request():

    response = client.post(
        "/api/chat",
        json={
            "collection_id": "repo-test",
            "question": "How does RepoMind work?",
            "top_k": 5
        }
    )

    assert response.status_code == 200

    assert "answer" in response.json()

    assert "sources" in response.json()


def test_invalid_top_k():

    response = client.post(
        "/api/chat",
        json={
            "collection_id": "repo-test",
            "question": "Explain the architecture",
            "top_k": 100
        }
    )

    assert response.status_code == 422


def test_unknown_repository():

    response = client.post(
        "/api/chat",
        json={
            "collection_id": "unknown-repository",
            "question": "Explain this repository"
        }
    )

    assert response.status_code == 404


def test_empty_question():

    response = client.post(
        "/api/chat",
        json={
            "collection_id": "repo-test",
            "question": ""
        }
    )

    assert response.status_code == 422