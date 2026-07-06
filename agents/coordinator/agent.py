from __future__ import annotations

from typing import Any

from google.adk import Context, Workflow
from google.adk.workflow import node

from agents._common import to_a2a_app
from agents.coordinator.specialists import (
    explanation_remote,
    reservation_remote,
    seat_finder_remote,
)
from agents.preference_parser.agent import preference_parser_agent
from agents.shared.models import RankedSeat, SeatCandidates, SeatPreference, TriedSeat
from agents.shared.preference import normalize_preference
from agents.shared.reservation import (
    build_failure_result,
    build_success_result,
    is_reserved_conflict,
)
from agents.shared.scoring import coerce_seat_candidates, rank_seat_candidates
from agents.shared.settings import MAX_RANKED_SEATS, MAX_RESERVATION_RETRIES
from agents.shared.utils import text

STATE_PREFERENCE = "seat_preference"
STATE_CANDIDATES = "seat_candidates"
STATE_RANKED_SEATS = "ranked_seats"
STATE_TRIED_SEATS = "tried_seats"


def build_finder_input(request_text: str, preference: SeatPreference) -> str:
    return "\n\n".join(
        [
            "Find available seats for this participant.",
            "Use the browser WebMCP tools to inspect the live reservation page.",
            "Return seat IDs, labels, tags, availability, and a short reason.",
            "Do not reserve a seat.",
            "",
            "Original request:",
            request_text,
            "Parsed preference:",
            preference.model_dump_json(indent=2),
        ]
    )


def build_explanation_input(
    preference: SeatPreference,
    candidates: SeatCandidates,
    ranked_seats: list[RankedSeat],
) -> str:
    return "\n\n".join(
        [
            "The Python workflow has already ranked these seats. Do not reorder them.",
            "Write a short explanation of the ranking for the final response.",
            "Preference:",
            preference.model_dump_json(indent=2),
            "Candidates:",
            candidates.model_dump_json(indent=2),
            "Code ranking:",
            "\n".join(f"{item.seatId}: score={item.score}; {item.reason}" for item in ranked_seats),
        ]
    )


def build_reservation_input(seat_id: str, preference: SeatPreference, ranked_seat: RankedSeat) -> str:
    return "\n".join(
        [
            "Reserve exactly one seat through reserve_seat.",
            f"seatId={seat_id}",
            f"score={ranked_seat.score}",
            f"reason={ranked_seat.reason}",
            f"preferred_tags={', '.join(preference.preferred_tags)}",
            "Attempt this seat once and return the tool result.",
        ]
    )


async def parse_preferences(ctx: Context, request_text: str) -> SeatPreference:
    parser_output = await ctx.run_node(
        preference_parser_agent,
        node_input=request_text,
        run_id="parse-preferences",
        use_sub_branch=True,
    )
    preference = normalize_preference(parser_output, original_request=request_text)
    ctx.state[STATE_PREFERENCE] = preference.model_dump()
    return preference


async def find_candidates(
    ctx: Context,
    request_text: str,
    preference: SeatPreference,
) -> SeatCandidates:
    finder_output = await ctx.run_node(
        seat_finder_remote,
        node_input=build_finder_input(request_text, preference),
        run_id="find-seats",
        use_sub_branch=True,
    )
    candidates = coerce_seat_candidates(finder_output)
    ctx.state[STATE_CANDIDATES] = candidates.model_dump()
    return candidates


async def rank_candidates(
    ctx: Context,
    preference: SeatPreference,
    candidates: SeatCandidates,
) -> list[RankedSeat]:
    ranked_seats = rank_seat_candidates(preference, candidates, limit=MAX_RANKED_SEATS)
    ctx.state[STATE_RANKED_SEATS] = [item.model_dump() for item in ranked_seats]

    if ranked_seats:
        await ctx.run_node(
            explanation_remote,
            node_input=build_explanation_input(preference, candidates, ranked_seats),
            run_id="explain-ranking",
            use_sub_branch=True,
        )
    return ranked_seats


async def reserve_ranked_candidates(
    ctx: Context,
    preference: SeatPreference,
    ranked_seats: list[RankedSeat],
) -> str:
    tried_seats: list[TriedSeat] = []
    max_attempts = 1 + MAX_RESERVATION_RETRIES

    for ranked_seat in ranked_seats[:max_attempts]:
        reservation_output = await ctx.run_node(
            reservation_remote,
            node_input=build_reservation_input(ranked_seat.seatId, preference, ranked_seat),
            run_id=f"reserve-{ranked_seat.seatId}",
            use_sub_branch=True,
        )
        tried = TriedSeat(
            seatId=ranked_seat.seatId,
            reason=ranked_seat.reason,
            result=text(reservation_output),
        )
        tried_seats.append(tried)
        ctx.state[STATE_TRIED_SEATS] = [item.model_dump() for item in tried_seats]

        if not is_reserved_conflict(reservation_output):
            result = build_success_result(
                seat_id=ranked_seat.seatId,
                preference=preference,
                ranked_seat=ranked_seat,
                tried_seats=tried_seats,
                reservation_output=reservation_output,
            )
            return result.message

    result = build_failure_result(
        preference=preference,
        ranked_seats=ranked_seats,
        tried_seats=tried_seats,
    )
    return result.message


@node(rerun_on_resume=True)
async def reserve_best_matching_seat(ctx: Context, user_request: Any) -> str:
    request_text = text(user_request) or text(ctx.user_content)
    preference = await parse_preferences(ctx, request_text)
    candidates = await find_candidates(ctx, request_text, preference)

    if not candidates.candidates:
        return "\n".join(
            [
                "条件に合う候補席を特定できませんでした。",
                "",
                f"希望タグ: {', '.join(preference.preferred_tags) or 'なし'}",
                f"避けたいタグ: {', '.join(preference.avoided_tags) or 'なし'}",
                "",
                "front / aisle / quiet / pair などの条件を少し緩めて、もう一度依頼してください。",
            ]
        )

    ranked_seats = await rank_candidates(ctx, preference, candidates)
    if not ranked_seats:
        return "候補席は見つかりましたが、ランキングを作成できませんでした。条件を少し変えてもう一度依頼してください。"

    return await reserve_ranked_candidates(ctx, preference, ranked_seats)


root_agent = Workflow(
    name="coordinator",
    description="Runs the coded seat search and reservation workflow.",
    edges=[
        ("START", reserve_best_matching_seat),
    ],
)

app = to_a2a_app(root_agent, default_port=8100)
