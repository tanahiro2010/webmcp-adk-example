"""Shared helpers for ADK A2A agents in this repository."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[1]


def ensure_repo_path() -> None:
    repo = str(REPO_ROOT)
    if repo not in sys.path:
        sys.path.insert(0, repo)


ensure_repo_path()
load_dotenv(REPO_ROOT / ".env")
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "false"


def remote_agent_card_url(env_name: str, default_base_url: str) -> str:
    base_url = os.getenv(env_name, default_base_url).rstrip("/")
    if base_url.endswith("/v1/card"):
        return base_url
    if base_url.endswith("/a2a"):
        return f"{base_url}/v1/card"
    if base_url.endswith("/.well-known/agent-card.json"):
        return base_url
    return f"{base_url}/.well-known/agent-card.json"


def to_a2a_app(agent, default_port: int):
    from a2a.types import AgentCapabilities, AgentCard, AgentSkill, TransportProtocol
    from google.adk.a2a.utils.agent_to_a2a import to_a2a

    host = os.getenv("A2A_HOST", "localhost")
    protocol = os.getenv("A2A_PROTOCOL", "http")
    port = int(os.getenv("PORT", str(default_port)))
    rpc_url = f"{protocol}://{host}:{port}/"
    agent_card = AgentCard(
        name=agent.name,
        description=agent.description or "An ADK A2A agent",
        url=rpc_url,
        version="1.0.0",
        default_input_modes=["text/plain"],
        default_output_modes=["text/plain"],
        capabilities=AgentCapabilities(streaming=False),
        skills=[
            AgentSkill(
                id=f"{agent.name}_skill",
                name=agent.name,
                description=agent.description or "Runs a seat reservation task.",
                tags=["adk", "a2a", "webmcp"],
            )
        ],
        preferred_transport=TransportProtocol.http_json,
        supports_authenticated_extended_card=False,
    )
    return to_a2a(agent, host=host, port=port, protocol=protocol, agent_card=agent_card)
