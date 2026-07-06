from __future__ import annotations

from google.adk.agents.remote_a2a_agent import RemoteA2aAgent

from agents._common import remote_agent_card_url


seat_finder_remote = RemoteA2aAgent(
    name="seat_finder_agent",
    agent_card=remote_agent_card_url("SEAT_FINDER_A2A_URL", "http://localhost:8101"),
    description="Finds available seats through imperative WebMCP tools.",
    use_legacy=False,
)

reservation_remote = RemoteA2aAgent(
    name="reservation_agent",
    agent_card=remote_agent_card_url("RESERVATION_A2A_URL", "http://localhost:8102"),
    description="Attempts one reservation through the declarative WebMCP form tool.",
    use_legacy=False,
)

explanation_remote = RemoteA2aAgent(
    name="explanation_agent",
    agent_card=remote_agent_card_url("EXPLANATION_A2A_URL", "http://localhost:8103"),
    description="Explains the Python-generated ranking without changing it.",
    use_legacy=False,
)
