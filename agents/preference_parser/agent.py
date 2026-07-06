from google.adk import Agent

from agents.shared.models import SeatPreference


preference_parser_agent = Agent(
    name="preference_parser_agent",
    model="gemini-2.0-flash",
    description=(
        "Convert a participant's seat request into SeatPreference. Supported tags are "
        "front, aisle, quiet, and pair. Put positive wishes in preferred_tags, unwanted "
        "conditions in avoided_tags, preserve nuance in free_text, and do not ask follow-up questions."
    ),
    mode="single_turn",
    output_schema=SeatPreference,
)
