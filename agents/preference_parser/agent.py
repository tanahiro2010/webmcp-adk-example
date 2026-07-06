from google.adk import Agent

from agents.shared.instructions import SEAT_TAG_GUIDE
from agents.shared.models import SeatPreference


preference_parser_agent = Agent(
    name="preference_parser_agent",
    model="gemini-2.0-flash",
    description="Parses a participant's natural-language seat request into seat preference tags.",
    mode="single_turn",
    instruction=f"""
You parse a participant's seat request into a SeatPreference object.

{SEAT_TAG_GUIDE}

Rules:
- Use only these preferred or avoided tags when possible: front, aisle, quiet, pair.
- Put positive wishes in preferred_tags.
- Put conditions the participant wants to avoid in avoided_tags.
- Keep the original nuance in free_text.
- Add short notes when the request is vague or when a tag is inferred.
- Do not ask follow-up questions. This hands-on keeps the flow single-turn.
""".strip(),
    output_schema=SeatPreference,
)

