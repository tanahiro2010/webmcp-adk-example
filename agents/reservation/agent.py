from google.adk import Agent

from agents._common import to_a2a_app
from tools.webmcp_tools import build_reservation_webmcp_toolset


root_agent = Agent(
    name="reservation_agent",
    model="gemini-2.0-flash",
    description="Attempts exactly one specified single-seat reservation.",
    mode="single_turn",
    instruction=f"""
Use the declarative WebMCP form tool reserve_seat for the specified seatId.

Tool rules:
- Use only reserve_seat.
- Attempt the specified seat exactly once.
- Do not call list_available_seats, get_seat_detail, or list_reservations.
- Do not retry. The Python workflow controls retry.
- Return the tool result and any error code exactly enough for the workflow to inspect.
""".strip(),
    tools=[build_reservation_webmcp_toolset()],
)

reservation_agent = root_agent
app = to_a2a_app(root_agent, default_port=8102)
