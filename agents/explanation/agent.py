from google.adk import Agent

from agents._common import to_a2a_app
from agents.shared.models import RankedSeats


root_agent = Agent(
    name="explanation_agent",
    model="gemini-2.0-flash",
    description=(
        "Explain the Python-generated seat ranking without changing seat order, scores, "
        "seat IDs, candidates, or reservation decisions."
    ),
    mode="single_turn",
    output_schema=RankedSeats,
)

explanation_agent = root_agent
app = to_a2a_app(root_agent, default_port=8103)
