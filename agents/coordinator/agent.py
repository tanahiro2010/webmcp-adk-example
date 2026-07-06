from __future__ import annotations

import re
from typing import Any

from google.adk import Context, Workflow
from google.adk.workflow import node

from agents.preference_parser.agent import preference_parser_agent
from agents.reservation.agent import reservation_agent
from agents.seat_ranker.agent import seat_ranker_agent
from agents.seat_finder.agent import seat_finder_agent
from agents.shared.instructions import FINAL_RESPONSE_EXPECTATIONS
from agents.shared.settings import MAX_RANKED_SEATS, MAX_RESERVATION_RETRIES


def _text_from_output(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return str(value)

    parts = getattr(value, "parts", None)
    if parts:
        return "\n".join(
            part.text for part in parts if getattr(part, "text", None)
        ).strip()

    return str(value)


def _extract_seat_ids(text: str) -> list[str]:
    seen: set[str] = set()
    seat_ids: list[str] = []
    for match in re.finditer(r"\b[A-Z][0-9]{1,3}\b|\bseat[-_][A-Za-z0-9-]+\b", text):
        seat_id = match.group(0)
        if seat_id not in seen:
            seen.add(seat_id)
            seat_ids.append(seat_id)
    return seat_ids


def _extract_ranked_seat_ids(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, dict):
        ranked = value.get("rankedSeats") or value.get("ranked_seats") or []
        return [item["seatId"] for item in ranked if isinstance(item, dict) and item.get("seatId")]

    ranked = getattr(value, "rankedSeats", None)
    if ranked:
        return [item.seatId for item in ranked if getattr(item, "seatId", None)]

    return _extract_seat_ids(_text_from_output(value))


def _is_reserved_conflict(text: str) -> bool:
    normalized = text.lower()
    return "seat_already_reserved" in normalized or "already reserved" in normalized


@node(rerun_on_resume=True)
async def reserve_best_matching_seat(ctx: Context, user_request: Any) -> str:
    request_text = _text_from_output(user_request) or _text_from_output(ctx.user_content)
    tried: list[dict[str, str]] = []

    preference_output = await ctx.run_node(
        preference_parser_agent,
        node_input=request_text,
        run_id="parse-preferences",
        use_sub_branch=True,
    )
    preference_text = _text_from_output(preference_output)

    finder_output = await ctx.run_node(
        seat_finder_agent,
        node_input="\n".join(
            [
                "Find available seats for this parsed preference.",
                "",
                "Original request:",
                request_text,
                "",
                "Parsed preference:",
                preference_text,
            ]
        ),
        run_id="find-seats",
        use_sub_branch=True,
    )
    finder_text = _text_from_output(finder_output)
    candidate_ids = _extract_seat_ids(finder_text)

    if not candidate_ids:
        return "\n".join(
            [
                "条件に合う候補席を特定できませんでした。",
                "",
                "finder の結果:",
                finder_text or "(empty)",
                "",
                "解析した希望:",
                preference_text or "(empty)",
                "",
                "front / aisle / quiet / pair などの条件を少し緩めて、もう一度依頼してください。",
            ]
        )

    ranker_output = await ctx.run_node(
        seat_ranker_agent,
        node_input="\n".join(
            [
                "Rank these seat candidates.",
                "",
                "Original request:",
                request_text,
                "",
                "Parsed preference:",
                preference_text,
                "",
                "Finder output:",
                finder_text,
                "",
                "Candidate IDs:",
                ", ".join(candidate_ids),
            ]
        ),
        run_id="rank-seats",
        use_sub_branch=True,
    )
    ranker_text = _text_from_output(ranker_output)
    ranked_ids = _extract_ranked_seat_ids(ranker_output)[:MAX_RANKED_SEATS]
    if not ranked_ids:
        ranked_ids = candidate_ids[:MAX_RANKED_SEATS]

    max_attempts = 1 + MAX_RESERVATION_RETRIES
    for seat_id in ranked_ids[:max_attempts]:
        reservation_input = (
            f"Reserve exactly one seat. seatId={seat_id}\n"
            f"Participant request: {request_text}\n"
            f"Parsed preference: {preference_text}\n"
            f"Ranking result: {ranker_text}\n"
            "Attempt this seat once and return the tool result."
        )
        reservation_output = await ctx.run_node(
            reservation_agent,
            node_input=reservation_input,
            run_id=f"reserve-{seat_id}",
            use_sub_branch=True,
        )
        reservation_text = _text_from_output(reservation_output)
        tried.append({"seatId": seat_id, "result": reservation_text})

        if not _is_reserved_conflict(reservation_text):
            return "\n".join(
                [
                    "予約ワークフローが完了しました。",
                    "",
                    f"予約した席 ID: {seat_id}",
                    "解析した希望:",
                    preference_text,
                    "",
                    "選定理由:",
                    ranker_text or finder_text,
                    "",
                    "予約結果:",
                    reservation_text,
                    "",
                    "予約者 connpass ID は予約サイトの設定値が使われています。",
                    "運営 BOARD_URL の予約閲覧ページで、自分の connpass ID が表示されることを確認してください。",
                    "",
                    FINAL_RESPONSE_EXPECTATIONS,
                ]
            )

    tried_lines = "\n".join(
        f"- {item['seatId']}: {item['result']}" for item in tried
    )
    return "\n".join(
        [
            "候補席を試しましたが、予約を完了できませんでした。",
            "",
            "試した候補:",
            tried_lines,
            "",
            "解析した希望:",
            preference_text,
            "",
            "ランキング結果:",
            ranker_text,
            "",
            "finder の候補理由:",
            finder_text,
            "",
            "front / aisle / quiet / pair などの条件を緩めて、もう一度依頼してください。",
        ]
    )


root_agent = Workflow(
    name="coordinator",
    description="Runs the coded seat search and reservation workflow.",
    edges=[
        ("START", reserve_best_matching_seat),
    ],
)
