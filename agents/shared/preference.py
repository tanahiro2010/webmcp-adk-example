from __future__ import annotations

from typing import Any

from agents.shared.models import SeatPreference
from agents.shared.utils import dump, text

SUPPORTED_TAGS = {"front", "aisle", "quiet", "pair"}
DEFAULT_PREFERRED_TAGS = ["quiet"]


def normalize_tags(values: list[str] | tuple[str, ...] | None) -> list[str]:
    tags: list[str] = []
    seen: set[str] = set()
    for value in values or []:
        tag = str(value).strip().lower()
        if tag in SUPPORTED_TAGS and tag not in seen:
            tags.append(tag)
            seen.add(tag)
    return tags


def normalize_preference(value: Any, *, original_request: str = "") -> SeatPreference:
    data = dump(value)
    if isinstance(data, dict):
        preference = SeatPreference.model_validate(data)
    else:
        preference = SeatPreference(free_text=text(value) or original_request)

    preferred_tags = normalize_tags(preference.preferred_tags)
    avoided_tags = normalize_tags(preference.avoided_tags)
    notes = list(preference.notes)

    if not preferred_tags and not avoided_tags:
        preferred_tags = list(DEFAULT_PREFERRED_TAGS)
        notes.append("No supported tag was detected, so quiet is used as a gentle default.")

    return SeatPreference(
        preferred_tags=preferred_tags,
        avoided_tags=avoided_tags,
        free_text=preference.free_text or original_request,
        notes=notes,
    )
