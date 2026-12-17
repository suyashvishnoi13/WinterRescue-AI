import logging

import httpx

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.agents.rescue_agent import (
    ask_agent,
    OLLAMA_HOST,
    OLLAMA_MODEL
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/agent",
    tags=["WinterRescue AI Agent"]
)


class AgentRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000
    )


@router.get("/health")
def agent_health():

    try:

        response = httpx.get(
            f"{OLLAMA_HOST}/api/tags",
            timeout=5
        )

        response.raise_for_status()

        models = [
            model["name"]
            for model in response.json().get(
                "models", []
            )
        ]

        return {
            "status": (
                "healthy"
                if OLLAMA_MODEL in models
                else "model_missing"
            ),
            "framework": "AWS Strands Agents SDK",
            "provider": "Ollama",
            "model": OLLAMA_MODEL,
            "ollama_connected": True,
            "model_available": OLLAMA_MODEL in models,
            "available_models": models
        }

    except Exception:

        return {
            "status": "unavailable",
            "ollama_connected": False,
            "model": OLLAMA_MODEL
        }


@router.post("/chat")
def chat(data: AgentRequest):

    try:

        return ask_agent(data.question)

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        logger.exception("Agent execution failed")

        raise HTTPException(
            status_code=503,
            detail=(
                "AI agent unavailable. "
                "Check Ollama and the backend terminal."
            )
        )


@router.get("/report")
def report():

    try:

        return ask_agent(
            "Generate an emergency situation report. "
            "Identify critical issues, inventory shortages, "
            "shelter shortages and recommended actions."
        )

    except Exception:

        logger.exception("Report generation failed")

        raise HTTPException(
            status_code=503,
            detail="Unable to generate AI report"
        )