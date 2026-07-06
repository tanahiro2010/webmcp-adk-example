from google.adk import Agent

from agents.shared.instructions import COMMON_CONSTRAINTS
from tools.webmcp_tools import build_reservation_webmcp_toolset


reservation_agent = Agent(
    name="reservation_agent",
    model="gemini-2.0-flash",
    description="Attempts exactly one specified single-seat reservation.",
    mode="single_turn",
    instruction=f"""
You reserve one specified seat through the WebMCP reserve_seat action.

{COMMON_CONSTRAINTS}

Tool rules:
- Use only reserve_seat.
- Attempt the specified seat exactly once.
- Do not search for alternatives.
- Do not call list_available_seats, get_seat_detail, or list_reservations.

Return a structured result:
- status: success or failure
- seatId
- code: include tool error code such as seat_already_reserved when available
- message: short human-readable result
- rawResult: include important fields returned by the tool
""".strip(),
    tools=[build_reservation_webmcp_toolset()],
)
