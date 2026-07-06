from google.adk import Agent

from agents._common import to_a2a_app
from agents.shared.instructions import SEAT_TAG_GUIDE
from tools.webmcp_tools import build_finder_webmcp_toolset


root_agent = Agent(
    name="seat_finder_agent",
    model="gemini-2.0-flash",
    description="Finds available single-seat candidates from WebMCP imperative tools.",
    mode="single_turn",
    instruction=f"""
Use the browser WebMCP tools to inspect the current seat board.

{SEAT_TAG_GUIDE}

Tool rules:
- Use only imperative WebMCP tools: list_available_seats, get_seat_detail, and list_reservations.
- Never call reserve_seat or any reservation tool.
- Return the raw useful facts: seat IDs, labels, tags, availability, details, and visible reservation state.
- Do not rank, retry, or decide the final seat. The Python workflow does that.
""".strip(),
    tools=[build_finder_webmcp_toolset()],
)

seat_finder_agent = root_agent
app = to_a2a_app(root_agent, default_port=8101)
