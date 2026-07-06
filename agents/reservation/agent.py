from google.adk import Agent

from agents._common import to_a2a_app
from tools.webmcp_tools import build_reservation_webmcp_toolset


root_agent = Agent(
    name="reservation_agent",
    model="gemini-2.0-flash",
    description=(
        "Use only the declarative WebMCP form tool reserve_seat to attempt the specified "
        "single-seat reservation once. Return the tool result so the Python workflow can inspect it."
    ),
    mode="single_turn",
    tools=[build_reservation_webmcp_toolset()],
)

reservation_agent = root_agent
app = to_a2a_app(root_agent, default_port=8102)
