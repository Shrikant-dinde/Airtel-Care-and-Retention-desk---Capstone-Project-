import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
OUTPUTS = ROOT / "outputs"


def main():
    tickets = pd.read_csv(ROOT / "data" / "clean" / "tickets.csv")
    extractions = pd.read_csv(OUTPUTS / "extraction_results.csv")
    accepted = extractions[extractions["status"] == "accepted"].copy()
    scores = pd.read_csv(OUTPUTS / "churn_scores.csv")
    accepted = accepted.merge(tickets[["ticket_id", "subscriber_id", "created_at"]], on="ticket_id")
    accepted = accepted.merge(scores, on="subscriber_id")

    urgency_rank = {"urgent": 0, "normal": 1, "low": 2}
    risk_rank = {"High": 0, "Medium": 1, "Low": 2}
    urgency_only = accepted.sort_values(
        ["_urgency", "created_at", "ticket_id"],
        key=lambda col: col.map(urgency_rank) if col.name == "_urgency" else col,
    ) if "_urgency" in accepted else accepted.assign(
        _urgency=accepted["urgency"].map(urgency_rank)
    ).sort_values(["_urgency", "created_at", "ticket_id"]).head(25)
    # Build both queues explicitly so the sort keys are unambiguous.
    urgency_work = accepted.copy()
    urgency_work["_urgency"] = urgency_work["urgency"].map(urgency_rank)
    urgency_queue = urgency_work.sort_values(["_urgency", "created_at", "ticket_id"]).head(25)

    risk_work = accepted.copy()
    risk_work["_urgency"] = risk_work["urgency"].map(urgency_rank)
    risk_work["_risk"] = risk_work["risk_band"].map(risk_rank)
    risk_queue = risk_work.sort_values(["_urgency", "_risk", "created_at", "ticket_id"]).head(25)

    priority = risk_queue[[
        "ticket_id", "subscriber_id", "urgency", "issue_type", "risk_band", "churn_probability"
    ]]
    priority.to_csv(OUTPUTS / "priority_queue.csv", index=False)

    features = pd.read_csv(OUTPUTS / "subscriber_features.csv")
    base_churn_rate = features["churned"].mean()
    def queue_churn(queue):
        ids = set(queue["subscriber_id"])
        subset = features[features["subscriber_id"].isin(ids)]
        return subset["churned"].mean() if len(subset) else 0

    risk_rate = queue_churn(risk_queue)
    evaluation = {
        "base_churn_rate": float(base_churn_rate),
        "urgency_only_distinct_subscribers": int(urgency_queue["subscriber_id"].nunique()),
        "urgency_only_churn_rate": float(queue_churn(urgency_queue)),
        "risk_aware_distinct_subscribers": int(risk_queue["subscriber_id"].nunique()),
        "risk_aware_churn_rate": float(risk_rate),
        "risk_aware_lift": float(risk_rate / base_churn_rate),
        "urgency_only_low_band_tickets": int((urgency_queue["risk_band"] == "Low").sum()),
    }
    (OUTPUTS / "queue_evaluation.json").write_text(json.dumps(evaluation, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
