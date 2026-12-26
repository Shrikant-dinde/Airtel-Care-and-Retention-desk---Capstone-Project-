import json


CONTRACT = {
    "reasoning": {"type": "string", "description": "one sentence"},
    "customer_name": {"type": ["string", "null"]},
    "product": {"type": ["string", "null"]},
    "issue_type": {"type": "enum", "values": ["billing", "technical", "cancellation", "other"]},
    "urgency": {"type": "enum", "values": ["urgent", "normal", "low"]},
    "refund_requested": {"type": "boolean"},
    "amount_inr": {"type": ["number", "null"]},
}


def clean_for_prompt(text):
    return " ".join(text.replace("!", "").split())


def build_prompt(text, feedback=""):
    lines = [
        "Write only valid JSON following this contract",
        json.dumps(CONTRACT, ensure_ascii=False),
    ]
    if feedback:
        lines.append(feedback)
    lines.append("MESSAGE: " + clean_for_prompt(text))
    return "\n".join(lines)


def parse(raw):
    try:
        value = json.loads(raw)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError("parse") from exc
    if not isinstance(value, dict):
        raise ValueError("parse")
    return value


def check(result):
    problems = []
    for key, rule in CONTRACT.items():
        if key not in result:
            problems.append("missing " + key)
            continue
        value = result[key]
        kind = rule["type"]
        if kind == "enum":
            if not isinstance(value, str) or value not in rule["values"]:
                problems.append("invalid " + key)
        elif kind == "string":
            if not isinstance(value, str):
                problems.append("invalid " + key)
        elif kind == "boolean":
            if not isinstance(value, bool):
                problems.append("invalid " + key)
        elif kind == ["string", "null"]:
            if value is not None and not isinstance(value, str):
                problems.append("invalid " + key)
        elif kind == ["number", "null"]:
            if value is not None and (
                isinstance(value, bool) or not isinstance(value, (int, float))
            ):
                problems.append("invalid " + key)
    return problems
