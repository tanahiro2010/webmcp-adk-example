from __future__ import annotations

from pydantic import BaseModel, Field


class SeatPreference(BaseModel):
    preferred_tags: list[str] = Field(
        default_factory=list,
        description="Positive seat tags requested by the participant. Use only front, aisle, quiet, or pair.",
    )
    avoided_tags: list[str] = Field(
        default_factory=list,
        description="Seat tags the participant wants to avoid. Use only front, aisle, quiet, or pair.",
    )
    free_text: str = Field(
        default="",
        description="The original request nuance that does not fit neatly into supported tags.",
    )
    notes: list[str] = Field(
        default_factory=list,
        description="Short parser notes when the request is vague or when a tag was inferred.",
    )


class SeatCandidate(BaseModel):
    seatId: str = Field(description="Stable seat identifier returned by the reservation board.")
    label: str = Field(default="", description="Human-readable seat label.")
    tags: list[str] = Field(
        default_factory=list,
        description="Seat tags from the live board, usually front, aisle, quiet, or pair.",
    )
    availability: str = Field(default="unknown", description="Live availability state from WebMCP.")
    detail: str = Field(default="", description="Short detail text returned by the seat detail tool.")
    finderReason: str = Field(default="", description="Fact-based reason why this seat was returned.")


class SeatCandidates(BaseModel):
    candidates: list[SeatCandidate] = Field(default_factory=list)


class RankedSeat(BaseModel):
    seatId: str = Field(description="Seat identifier copied from the candidate list.")
    score: int = Field(ge=1, le=10, description="Deterministic Python score from 1 to 10.")
    reason: str = Field(description="Reason produced by Python scoring logic.")
    tradeoffs: list[str] = Field(default_factory=list, description="Known drawbacks from Python scoring logic.")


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
