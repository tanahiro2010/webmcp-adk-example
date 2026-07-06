from __future__ import annotations

from typing import Any

from agents.shared.instructions import FINAL_RESPONSE_EXPECTATIONS
from agents.shared.models import RankedSeat, ReservationWorkflowResult, SeatPreference, TriedSeat
from agents.shared.utils import text


def is_reserved_conflict(value: Any) -> bool:
    normalized = text(value).lower()
    return "seat_already_reserved" in normalized or "already reserved" in normalized


def build_success_result(
    *,
    seat_id: str,
    preference: SeatPreference,
    ranked_seat: RankedSeat | None,
    tried_seats: list[TriedSeat],
    reservation_output: Any,
) -> ReservationWorkflowResult:
    reason = ranked_seat.reason if ranked_seat else "Selected by workflow ranking."
    message = "\n".join(
        [
            "予約ワークフローが完了しました。",
            "",
            f"予約した席 ID: {seat_id}",
            f"選定理由: {reason}",
            f"希望タグ: {', '.join(preference.preferred_tags) or 'なし'}",
            f"避けたいタグ: {', '.join(preference.avoided_tags) or 'なし'}",
            "",
            "予約結果:",
            text(reservation_output),
            "",
            "予約者 connpass ID は予約サイトの設定値が使われています。",
            "運営 BOARD_URL の予約閲覧ページで、自分の connpass ID が表示されることを確認してください。",
            "",
            FINAL_RESPONSE_EXPECTATIONS,
        ]
    )
    return ReservationWorkflowResult(
        status="success",
        triedSeats=tried_seats,
        finalSeatId=seat_id,
        message=message,
    )


def build_failure_result(
    *,
    preference: SeatPreference,
    ranked_seats: list[RankedSeat],
    tried_seats: list[TriedSeat],
) -> ReservationWorkflowResult:
    tried_lines = "\n".join(f"- {item.seatId}: {item.result}" for item in tried_seats) or "- none"
    ranked_lines = "\n".join(
        f"- {item.seatId}: score={item.score}; {item.reason}" for item in ranked_seats
    ) or "- none"
    message = "\n".join(
        [
            "候補席を試しましたが、予約を完了できませんでした。",
            "",
            "試した候補:",
            tried_lines,
            "",
            "ランキング:",
            ranked_lines,
            "",
            f"希望タグ: {', '.join(preference.preferred_tags) or 'なし'}",
            f"避けたいタグ: {', '.join(preference.avoided_tags) or 'なし'}",
            "",
            "front / aisle / quiet / pair などの条件を緩めて、もう一度依頼してください。",
        ]
    )
    return ReservationWorkflowResult(
        status="failure",
        triedSeats=tried_seats,
        finalSeatId=None,
        message=message,
    )
