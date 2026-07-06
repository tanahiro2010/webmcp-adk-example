from google.adk import Agent

from agents.shared.instructions import COMMON_CONSTRAINTS, SEAT_TAG_GUIDE
from agents.shared.settings import MAX_SEAT_CANDIDATES
from tools.webmcp_tools import build_finder_webmcp_toolset


seat_finder_agent = Agent(
    name="seat_finder_agent",
    model="gemini-2.0-flash",
    description="Finds available single-seat candidates from WebMCP imperative tools.",
    mode="single_turn",
    instruction=f"""
You find candidate seats for a participant.

{SEAT_TAG_GUIDE}

{COMMON_CONSTRAINTS}

Tool rules:
- Use only imperative WebMCP tools: list_available_seats, get_seat_detail, and list_reservations.
- Never call reserve_seat or any reservation action.
- Start with list_available_seats. Use get_seat_detail for promising seats when more detail helps.
- Use list_reservations only to avoid conflicting with already visible bookings.

Return up to {MAX_SEAT_CANDIDATES} candidates. For each candidate include:
- seatId
- label or display name if available
- matching tags
- a concise reason connected to the participant's preference
- any tradeoff or uncertainty

If no good candidate exists, say so and suggest which condition to relax.
""".strip(),
    tools=[build_finder_webmcp_toolset()],
)
