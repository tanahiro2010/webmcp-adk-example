from __future__ import annotations

import json
from typing import Any


def dump(value: Any) -> Any:
    if value is None:
        return None
    if hasattr(value, "model_dump"):
        return value.model_dump()
    if isinstance(value, list):
        return [dump(item) for item in value]
    if isinstance(value, tuple):
        return [dump(item) for item in value]
    if isinstance(value, dict):
        return {key: dump(item) for key, item in value.items()}
    return value


def text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if hasattr(value, "model_dump_json"):
        return value.model_dump_json(indent=2)
    if isinstance(value, dict | list):
        return json.dumps(dump(value), ensure_ascii=False, indent=2)

    parts = getattr(value, "parts", None)
    if parts:
        return "\n".join(part.text for part in parts if getattr(part, "text", None)).strip()

    return str(value).strip()


def jsonish(value: Any) -> dict[str, Any] | list[Any] | None:
    data = dump(value)
    if isinstance(data, dict | list):
        return data

    raw = text(value)
    if not raw:
        return None
    if raw.startswith("```json"):
        raw = raw.removeprefix("```json").removesuffix("```").strip()
    elif raw.startswith("```"):
        raw = raw.removeprefix("```").removesuffix("```").strip()

    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        return None
    return parsed if isinstance(parsed, dict | list) else None
