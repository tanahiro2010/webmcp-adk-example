from __future__ import annotations

import re
from typing import Any

from agents.shared.models import RankedSeat, SeatCandidate, SeatCandidates, SeatPreference
from agents.shared.settings import MAX_RANKED_SEATS, MAX_SEAT_CANDIDATES
from agents.shared.utils import dump, text

SEAT_ID_PATTERN = re.compile(r"\b[A-Z][0-9]{1,3}\b|\bseat[-_][A-Za-z0-9-]+\b")
TAG_PATTERN = re.compile(r"\b(front|aisle|quiet|pair)\b", re.IGNORECASE)


def extract_seat_ids(value: Any) -> list[str]:
    seen: set[str] = set()
    seat_ids: list[str] = []
    for match in SEAT_ID_PATTERN.finditer(text(value)):
        seat_id = match.group(0)
        if seat_id not in seen:
            seen.add(seat_id)
            seat_ids.append(seat_id)
    return seat_ids


def _candidate_from_dict(data: dict[str, Any]) -> SeatCandidate | None:
    seat_id = data.get("seatId") or data.get("seat_id") or data.get("id")
    if not seat_id:
        return None
    tags = data.get("tags") or data.get("matchingTags") or data.get("matching_tags") or []
    if isinstance(tags, str):
        tags = TAG_PATTERN.findall(tags)
    return SeatCandidate(
        seatId=str(seat_id),
        label=str(data.get("label") or data.get("name") or seat_id),
        tags=[str(tag).lower() for tag in tags if str(tag).lower() in {"front", "aisle", "quiet", "pair"}],
        availability=str(data.get("availability") or data.get("status") or "available"),
        detail=text(data.get("detail") or data.get("raw") or ""),
        finderReason=str(data.get("finderReason") or data.get("reason") or ""),
    )


def coerce_seat_candidates(value: Any) -> SeatCandidates:
    data = dump(value)
    raw_candidates: list[Any] = []
    if isinstance(data, dict):
        raw_candidates = data.get("candidates") or data.get("seats") or []
    elif isinstance(data, list):
        raw_candidates = data

    candidates: list[SeatCandidate] = []
    for item in raw_candidates:
        if isinstance(item, dict):
            candidate = _candidate_from_dict(item)
            if candidate:
                candidates.append(candidate)

    if candidates:
        return SeatCandidates(candidates=candidates[:MAX_SEAT_CANDIDATES])

    raw_text = text(value)
    for seat_id in extract_seat_ids(raw_text)[:MAX_SEAT_CANDIDATES]:
        window_start = max(0, raw_text.find(seat_id) - 120)
        window_end = raw_text.find(seat_id) + 240
        snippet = raw_text[window_start:window_end]
        tags = [tag.lower() for tag in TAG_PATTERN.findall(snippet)]
        candidates.append(
            SeatCandidate(
                seatId=seat_id,
                label=seat_id,
                tags=list(dict.fromkeys(tags)),
                availability="available",
                detail=snippet.strip(),
                finderReason="Extracted from finder output.",
            )
        )
    return SeatCandidates(candidates=candidates)


def score_candidate(preference: SeatPreference, candidate: SeatCandidate) -> RankedSeat:
    tags = set(candidate.tags)
    preferred = set(preference.preferred_tags)
    avoided = set(preference.avoided_tags)
    matched = sorted(tags & preferred)
    avoided_hits = sorted(tags & avoided)

    score = 5
    score += len(matched) * 2
    score -= len(avoided_hits) * 3
    if candidate.availability.lower() in {"reserved", "unavailable", "false"}:
        score -= 5
    if candidate.finderReason:
        score += 1
    score = max(1, min(10, score))

    reason_bits = []
    if matched:
        reason_bits.append(f"matches preferred tags: {', '.join(matched)}")
    if not matched:
        reason_bits.append("keeps the request feasible even without a direct tag match")
    tradeoffs = [f"matches avoided tag: {tag}" for tag in avoided_hits]
    if not candidate.tags:
        tradeoffs.append("seat tags were not available in the finder output")

    return RankedSeat(
        seatId=candidate.seatId,
        score=score,
        reason="; ".join(reason_bits),
        tradeoffs=tradeoffs,
    )


def rank_seat_candidates(
    preference: SeatPreference,
    candidates: SeatCandidates,
    *,
    limit: int = MAX_RANKED_SEATS,
) -> list[RankedSeat]:
    ranked = [score_candidate(preference, candidate) for candidate in candidates.candidates]
    ranked.sort(key=lambda item: (-item.score, item.seatId))
    return ranked[:limit]
