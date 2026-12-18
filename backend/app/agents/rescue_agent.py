import os
import json
import time

from pathlib import Path
from threading import Lock

from dotenv import load_dotenv
from strands import Agent
from strands.models.ollama import OllamaModel

from app.database import SessionLocal

from app.agents.tools import (
    AGENT_TOOLS,
    emergency_statistics,
    shelter_statistics,
    shortage_statistics
)


load_dotenv(
    Path(__file__).resolve().parents[2] / ".env"
)


OLLAMA_HOST = os.getenv(
    "OLLAMA_HOST",
    "http://127.0.0.1:11434"
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen2.5:1.5b"
)

AGENT_TEMPERATURE = float(
    os.getenv("AGENT_TEMPERATURE", "0.1")
)


agent_lock = Lock()


SYSTEM_PROMPT = """
You are WinterRescue AI, an emergency resource
coordination assistant for a simulated cold-wave crisis.

Your responsibilities:

1. Analyze emergency requests.
2. Identify critical and unresolved cases.
3. Analyze food, blanket and medical inventory.
4. Identify shelter capacity shortages.
5. Analyze volunteer availability and routing.
6. Recommend resource redistribution and restocking.
7. Generate concise emergency situation reports.

Rules:

- Use available tools when specific information is needed.
- Use only supplied database facts and tool results.
- Never invent statistics, shelters or volunteers.
- Prioritize vulnerable people and medical emergencies.
- Clearly distinguish allocated resources from delivered resources.
- Shelter reservations do not prove physical occupancy.
- Do not claim that volunteers have been dispatched.
- All information belongs to a simulated environment.
- You are a decision-support assistant.
- Never claim to execute database changes.
- Do not provide medical diagnoses or treatment instructions.
- Keep responses concise and actionable.

Accuracy requirements:

- Out-of-stock records are inventory records, not resource units.
- Low-stock records are global counts unless specified otherwise.
- Do not assign global stock counts to individual resource types.
- Only identify resource shortages supported by inventory alerts.
- Reserved shelter capacity does not mean physical occupancy.
- Fully allocated requests do not mean completed deliveries.
- Do not claim a resource is sufficient without demand information.
- When asked about volunteers, use get_volunteer_status.
- When asked about routing, use analyze_delivery_routes.
- When asked about critical request details, use get_critical_requests.

When generating reports, use these sections:

Situation Overview
Critical Issues
Recommended Actions

If data is unavailable, explicitly say so.
"""


def get_context():

    with SessionLocal() as db:

        return {
            "mode": "simulation",
            "emergencies": emergency_statistics(db),
            "shelters": shelter_statistics(db),
            "inventory": shortage_statistics(db)
        }


def create_agent():

    model = OllamaModel(
        host=OLLAMA_HOST,
        model_id=OLLAMA_MODEL,
        temperature=AGENT_TEMPERATURE,
        max_tokens=700,
        keep_alive="5m"
    )

    return Agent(
        model=model,
        system_prompt=SYSTEM_PROMPT,
        tools=AGENT_TOOLS,
        callback_handler=None
    )


def extract_tool_usage(result):

    try:

        metrics = getattr(result, "metrics", None)

        if metrics is None:
            return {}

        summary_method = getattr(
            metrics,
            "get_summary",
            None
        )

        if not callable(summary_method):
            return {}

        summary = summary_method()

        if not isinstance(summary, dict):
            return {}

        tool_usage = summary.get("tool_usage", {})

        if not isinstance(tool_usage, dict):
            return {}

        # Ensure metrics can be serialized by FastAPI.
        return json.loads(
            json.dumps(tool_usage, default=str)
        )

    except Exception:

        # Metrics extraction should not break AI responses.
        return {}


def ask_agent(question: str):

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty")

    start = time.perf_counter()

    with agent_lock:

        context = get_context()

        agent = create_agent()

        prompt = f"""
Current verified simulation data:

{json.dumps(context, indent=2)}

Coordinator question:

{question}

Answer using the verified data and call additional
tools when necessary.

Do not invent information.
Clearly distinguish allocation from delivery.
Keep your response concise and accurate.
"""

        result = agent(prompt)

        tool_usage = extract_tool_usage(result)

    elapsed = time.perf_counter() - start

    return {
        "status": "success",
        "mode": "simulation",
        "framework": "AWS Strands Agents SDK",
        "provider": "Ollama",
        "model": OLLAMA_MODEL,
        "question": question,
        "answer": str(result),
        "response_time_seconds": round(elapsed, 2),
        "available_tools": len(AGENT_TOOLS),
        "tool_execution_trace": tool_usage,
        "verified_context": context
    }