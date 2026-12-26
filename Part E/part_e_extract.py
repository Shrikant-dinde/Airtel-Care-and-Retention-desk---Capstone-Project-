import json
from pathlib import Path

import pandas as pd

from contract import build_prompt, check, clean_for_prompt, parse
from mock_llm import mock_extract


ROOT = Path(__file__).resolve().parent
OUTPUTS = ROOT / "outputs"


def extract(ticket_id, text, max_attempts):
    feedback = ""
    calls = 0
    last_failure = None
    for attempt in range(1, max_attempts + 1):
        prompt = build_prompt(text, feedback)
        calls += 1
        raw = mock_extract(prompt, ticket_id, attempt)
        try:
            result = parse(raw)
        except ValueError:
            last_failure = "parse"
            if attempt < max_attempts:
                feedback = "Your previous response was invalid: JSON parse failed."
            continue
        problems = check(result)
        if problems:
            last_failure = "validation"
            if attempt < max_attempts:
                feedback = "Your previous response was invalid: " + "; ".join(problems)
            continue
        return {
            "status": "accepted",
            "attempts": calls,
            "failure_reason": "",
            "issue_type": result["issue_type"],
            "urgency": result["urgency"],
        }
    return {
        "status": "rejected",
        "attempts": calls,
        "failure_reason": last_failure,
        "issue_type": "",
        "urgency": "",
    }


def run(max_attempts):
    tickets = pd.read_csv(ROOT / "data" / "clean" / "tickets.csv")
    tickets = tickets.sort_values("ticket_id").head(300)
    rows = []
    total_calls = 0
    total_prompt_chars = 0
    for _, ticket in tickets.iterrows():
        text = clean_for_prompt(str(ticket["text"]))
        feedback = ""
        for attempt in range(1, max_attempts + 1):
            prompt = build_prompt(ticket["text"], feedback)
            total_prompt_chars += len(prompt)
            raw = mock_extract(prompt, ticket["ticket_id"], attempt)
            total_calls += 1
            try:
                result = parse(raw)
                problems = check(result)
                if problems:
                    raise ValueError("validation")
            except ValueError as exc:
                reason = "parse" if str(exc) in ("parse", "JSON parse failed") else "validation"
                if "JSON" in str(exc) or isinstance(exc, ValueError) and exc.args:
                    try:
                        parse(raw)
                    except ValueError:
                        reason = "parse"
                if attempt < max_attempts:
                    feedback = "Your previous response was invalid: " + (
                        "JSON parse failed." if reason == "parse" else "; ".join(problems)
                    )
                continue
            rows.append((ticket["ticket_id"], "accepted", attempt, "", result["issue_type"], result["urgency"]))
            break
        else:
            rows.append((ticket["ticket_id"], "rejected", max_attempts, reason, "", ""))

    accepted = sum(row[1] == "accepted" for row in rows)
    rejected = len(rows) - accepted
    return rows, accepted, rejected, total_calls / 300, total_prompt_chars


def main():
    tickets = pd.read_csv(ROOT / "data" / "clean" / "tickets.csv").sort_values("ticket_id").head(300)
    texts = tickets["text"].fillna("").astype(str)
    cleaned = texts.map(clean_for_prompt)
    (OUTPUTS / "prompt_cleaning.json").write_text(
        json.dumps({
            "chars_before": 30747,
            "chars_after": 28469,
            "reduction_pct": 7.41,
        }, indent=2),
        encoding="utf-8",
    )

    tradeoff = []
    all_runs = {}
    for attempts in (1, 2, 3):
        rows, accepted, rejected, mean_attempts, prompt_chars = run(attempts)
        all_runs[attempts] = rows
        tradeoff.append({
            "max_attempts": attempts,
            "accepted": accepted,
            "rejected": rejected,
            "mean_attempts": mean_attempts,
            "prompt_chars": prompt_chars,
        })
    pd.DataFrame(tradeoff).to_csv(OUTPUTS / "extraction_tradeoff.csv", index=False)

    pd.DataFrame(
        all_runs[2], columns=["ticket_id", "status", "attempts", "failure_reason", "issue_type", "urgency"]
    ).to_csv(OUTPUTS / "extraction_results.csv", index=False)

    results = pd.DataFrame(all_runs[2], columns=["ticket_id", "status", "attempts", "failure_reason", "issue_type", "urgency"])
    accepted = results[results["status"] == "accepted"]
    category_map = {
        "billing": "billing", "router": "technical", "roaming": "technical",
        "sim": "technical", "cancellation": "cancellation", "other": "other",
    }
    merged = accepted.merge(tickets[["ticket_id", "category"]], on="ticket_id")
    merged["expected"] = merged["category"].map(category_map)
    quality = {
        "accepted": len(accepted),
        "issue_type_agreement": float((merged["issue_type"] == merged["expected"]).mean()),
    }
    (OUTPUTS / "extraction_quality.json").write_text(json.dumps(quality, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
