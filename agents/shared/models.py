from __future__ import annotations

from pydantic import BaseModel, Field


class SeatPreference(BaseModel):
    preferred_tags: list[str] = Field(default_factory=list)
    avoided_tags: list[str] = Field(default_factory=list)
    free_text: str = ""
    notes: list[str] = Field(default_factory=list)


class SeatCandidate(BaseModel):
    seatId: str
    label: str = ""
    tags: list[str] = Field(default_factory=list)
    availability: str = "unknown"
    detail: str = ""
    finderReason: str = ""


class SeatCandidates(BaseModel):
    candidates: list[SeatCandidate] = Field(default_factory=list)


class RankedSeat(BaseModel):
    seatId: str
    score: int = Field(ge=1, le=10)
    reason: str
    tradeoffs: list[str] = Field(default_factory=list)


class RankedSeats(BaseModel):
    rankedSeats: list[RankedSeat] = Field(default_factory=list)
    summary: str = ""


class TriedSeat(BaseModel):
    seatId: str
    reason: str = ""
    result: str = ""


class ReservationWorkflowResult(BaseModel):
    status: str
    triedSeats: list[TriedSeat] = Field(default_factory=list)
    finalSeatId: str | None = None
    message: str

