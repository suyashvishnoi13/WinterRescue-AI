import pytest

from unittest.mock import patch, MagicMock

from fastapi.testclient import TestClient

from app.main import app

from app.agents.rescue_agent import ask_agent
from app.agents.tools import AGENT_TOOLS


client = TestClient(app)


MOCK_CONTEXT = {
    "mode": "simulation",
    "emergencies": {
        "total_requests": 500,
        "pending_requests": 59
    },
    "shelters": {
        "available_capacity": 0
    },
    "inventory": {
        "resources": {
            "blanket": 22,
            "food": 251,
            "medical": 454
        }
    }
}


def test_agent_tools_count():

    assert len(AGENT_TOOLS) == 8


def test_agent_empty_question():

    with pytest.raises(ValueError):
        ask_agent("   ")


@patch("app.agents.rescue_agent.create_agent")
@patch("app.agents.rescue_agent.get_context")
def test_agent_response(mock_context, mock_agent):

    mock_context.return_value = MOCK_CONTEXT

    instance = MagicMock()

    instance.return_value = (
        "Blanket inventory is low. "
        "Prioritize restocking."
    )

    mock_agent.return_value = instance

    result = ask_agent("Analyze inventory")

    assert result["status"] == "success"
    assert result["provider"] == "Ollama"
    assert result["available_tools"] == 8
    assert "restocking" in result["answer"]


@patch("app.agents.rescue_agent.create_agent")
@patch("app.agents.rescue_agent.get_context")
def test_verified_context(mock_context, mock_agent):

    mock_context.return_value = MOCK_CONTEXT

    mock_agent.return_value = MagicMock(
        return_value="Situation analyzed"
    )

    result = ask_agent("Generate report")

    assert result["verified_context"] == MOCK_CONTEXT


def test_agent_routes_registered():

    paths = app.openapi()["paths"]

    assert "/api/agent/health" in paths
    assert "/api/agent/chat" in paths
    assert "/api/agent/report" in paths


def test_invalid_chat_request():

    response = client.post(
        "/api/agent/chat",
        json={"question": ""}
    )

    assert response.status_code == 422


@patch("app.routers.agent.ask_agent")
def test_chat_endpoint(mock_agent):

    mock_agent.return_value = {
        "status": "success",
        "answer": "22 blankets remaining"
    }

    response = client.post(
        "/api/agent/chat",
        json={"question": "How many blankets remain?"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"


@patch("app.routers.agent.ask_agent")
def test_report_endpoint(mock_agent):

    mock_agent.return_value = {
        "status": "success",
        "answer": "Emergency report generated"
    }

    response = client.get("/api/agent/report")

    assert response.status_code == 200


@patch("app.routers.agent.ask_agent")
def test_agent_failure(mock_agent):

    mock_agent.side_effect = RuntimeError(
        "Ollama unavailable"
    )

    response = client.post(
        "/api/agent/chat",
        json={"question": "Analyze emergency"}
    )

    assert response.status_code == 503


@patch("app.routers.agent.httpx.get")
def test_ollama_unavailable(mock_get):

    mock_get.side_effect = ConnectionError(
        "Connection refused"
    )

    response = client.get("/api/agent/health")

    assert response.status_code == 200
    assert response.json()["ollama_connected"] is False