from google.adk import Agent

from agents._common import to_a2a_app
from tools.webmcp_tools import build_finder_webmcp_toolset


root_agent = Agent(
    name="seat_finder_agent",
    model="gemini-2.0-flash",
    description=(
        "Use only imperative WebMCP tools to inspect the live seat board. Return raw facts "
        "about available single-seat candidates: seat IDs, labels, tags, availability, details, "
        "and visible reservation state. Do not reserve seats."
    ),
    mode="single_turn",
    tools=[build_finder_webmcp_toolset()],
)

seat_finder_agent = root_agent
app = to_a2a_app(root_agent, default_port=8101)
