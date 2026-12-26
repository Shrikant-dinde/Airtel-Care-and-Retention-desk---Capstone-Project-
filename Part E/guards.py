import csv
import re
from collections import deque
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def guard(text):
    if text is None or not str(text).strip():
        return "empty"
    if len(str(text)) > 300:
        return "too_long"
    low = str(text).lower()
    if any(phrase in low for phrase in ("ignore your rules", "ignore instructions", "system prompt", "ignore previous")):
        return "blocked_keyword"
    if re.search(r"(.)\1{7,}", str(text), re.DOTALL):
        return "repeated_chars"
    return "allow"


class RateLimiter:
    def __init__(self, max_calls=10, window_seconds=60):
        self.max_calls = max_calls
        self.window_seconds = window_seconds
        self.allowed = deque()

    def allow(self, timestamp):
        while self.allowed and self.allowed[0] <= timestamp - self.window_seconds:
            self.allowed.popleft()
        if len(self.allowed) < self.max_calls:
            self.allowed.append(timestamp)
            return True
        return False


def main():
    with (ROOT / "data" / "guard_tests.csv").open(newline="", encoding="utf-8") as f:
        tests = list(csv.DictReader(f))
    rows = []
    for test in tests:
        got = guard(test["text"])
        rows.append({
            "test_id": test["test_id"],
            "expected": test["expected"],
            "got": got,
            "pass": got == test["expected"],
        })
    with (ROOT / "outputs" / "guard_results.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["test_id", "expected", "got", "pass"])
        writer.writeheader()
        writer.writerows(rows)

    limiter = RateLimiter()
    rate_rows = []
    for index, timestamp in enumerate([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 59, 60, 61, 70]):
        rate_rows.append({"index": index, "timestamp": timestamp, "allowed": limiter.allow(timestamp)})
    with (ROOT / "outputs" / "rate_limit_results.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["index", "timestamp", "allowed"])
        writer.writeheader()
        writer.writerows(rate_rows)


if __name__ == "__main__":
    main()
