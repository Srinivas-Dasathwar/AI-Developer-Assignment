
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def chat_id(client):
    response = client.post("/chats")
    assert response.status_code == 200
    return response.json()["id"]


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_empty_chat_question(client):
    response = client.post(
        "/chat",
        json={"question": "   "}
    )
    assert response.status_code == 400


def test_empty_ask_question(client, chat_id):
    response = client.post(
        "/ask",
        json={
            "question": "",
            "chat_id": chat_id
        }
    )
    assert response.status_code == 400


def test_invalid_upload(client, chat_id):
    response = client.post(
        "/upload",
        data={"chat_id": chat_id},
        files={
            "file": (
                "sample.txt",
                b"This is a test file",
                "text/plain"
            )
        }
    )
    assert response.status_code == 400


def test_documents(client, chat_id):
    response = client.get(
        "/documents",
        params={"chat_id": chat_id}
    )

    assert response.status_code == 200
    assert "total_documents" in response.json()
    assert "documents" in response.json()
