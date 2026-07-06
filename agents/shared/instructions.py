SEAT_TAG_GUIDE = """
Seat tag guide:
- front: close to the front of the room or screen.
- aisle: easy to enter and leave from an aisle.
- quiet: good for participants who want fewer distractions.
- pair: pair-friendly for participants attending together. This is not multi-seat booking.
""".strip()

COMMON_CONSTRAINTS = """
Common constraints:
- This domain supports single-seat booking only.
- Use the configured connpass ID from the booking site; do not ask the participant to expose secrets.
- Treat WebMCP tool results as the source of truth.
- Keep Japanese responses concise and workshop-friendly unless the user asks for another language.
""".strip()

FINAL_RESPONSE_EXPECTATIONS = """
Final response expectations:
- Be explicit about what was tried and what happened.
- Do not claim success unless reserve_seat returned success.
- Mention that the participant should confirm the booking in the browser at BOARD_URL.
""".strip()
