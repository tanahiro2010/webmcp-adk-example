from google.adk import Agent

from agents._common import to_a2a_app
from agents.shared.instructions import SEAT_TAG_GUIDE
from agents.shared.models import RankedSeats


root_agent = Agent(
    name="explanation_agent",
    model="gemini-2.0-flash",
    description="Explains the Python-generated seat ranking and reservation outcome.",
    mode="single_turn",
    instruction=f"""
Explain a seat ranking that was already computed by Python code.

{SEAT_TAG_GUIDE}

Rules:
- Do not reorder seats.
- Do not invent new candidates.
- Keep the Python score and seatId unchanged.
- Summarize why the top seat is reasonable.
- Mention tradeoffs if they are already present.
- Do not reserve seats.
""".strip(),
    output_schema=RankedSeats,
)

explanation_agent = root_agent
app = to_a2a_app(root_agent, default_port=8103)
