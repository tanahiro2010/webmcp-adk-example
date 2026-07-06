from google.adk import Agent

from agents.shared.instructions import COMMON_CONSTRAINTS, SEAT_TAG_GUIDE
from agents.shared.models import RankedSeats
from agents.shared.settings import MAX_RANKED_SEATS


seat_ranker_agent = Agent(
    name="seat_ranker_agent",
    model="gemini-2.0-flash",
    description="Ranks seat candidates against parsed participant preferences.",
    mode="single_turn",
    instruction=f"""
You rank available seat candidates for a single-seat reservation.

{SEAT_TAG_GUIDE}

{COMMON_CONSTRAINTS}

Ranking rules:
- Use only candidates provided in the input.
- Prefer seats whose tags match the parsed preferred_tags.
- Penalize seats that match avoided_tags.
- Consider finderReason and detail when tags are tied.
- Return up to {MAX_RANKED_SEATS} ranked seats.
- Score each seat from 1 to 10.
- Explain the strongest reason and any tradeoffs.
- Do not reserve seats.
""".strip(),
    output_schema=RankedSeats,
)

