import json


def style_from_column(raw: str | None) -> dict:
    if not raw:
        return {}
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return {}
    return data if isinstance(data, dict) else {}


def style_to_column(style: dict) -> str:
    return json.dumps(style)
