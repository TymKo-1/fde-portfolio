"""Offline FDE demo: turn ambiguous account-review evidence into an audit-ready queue.

All bundled inputs are synthetic. No network requests or model credentials.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


FIELDS = ("account_id", "industry", "evidence", "visual_gap", "business_fit", "complexity")


@dataclass(frozen=True)
class Account:
    account_id: str
    industry: str
    evidence: str
    visual_gap: float
    business_fit: float
    complexity: float


@dataclass(frozen=True)
class Decision:
    account_id: str
    priority: str
    score: float | None
    confidence: str
    reason: str
    review_required: bool


def _score(value: str) -> float:
    number = float(value)
    if not 0 <= number <= 10:
        raise ValueError("score must be between 0 and 10")
    return number


def parse_account(row: dict[str, str]) -> Account:
    account_id = row.get("account_id", "").strip()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", account_id):
        raise ValueError("invalid account_id")
    industry = row.get("industry", "").strip()
    if not industry:
        raise ValueError("missing industry")
    return Account(account_id, industry, row.get("evidence", "").strip(),
                   *(_score(row.get(field, "")) for field in FIELDS[3:]))


def checked_judgment(value: Any) -> tuple[str, str] | None:
    """Validate the contract of an upstream LLM; never let model text execute code."""
    if not isinstance(value, dict) or set(value) != {"confidence", "rationale"}:
        return None
    confidence, rationale = value["confidence"], value["rationale"]
    if confidence not in ("high", "medium", "low") or not isinstance(rationale, str):
        return None
    rationale = rationale.strip()
    if not 1 <= len(rationale) <= 220 or any(ord(c) < 32 for c in rationale):
        return None
    return confidence, rationale


def decide(account: Account, model_output: Any = None) -> Decision:
    """Deterministic routing, with an upstream annotation treated as untrusted."""
    if not account.evidence:
        return Decision(account.account_id, "REVIEW", None, "low", "No supporting evidence.", True)
    score = round(.4 * account.visual_gap + .4 * account.business_fit + .2 * account.complexity, 2)
    judgment = checked_judgment(model_output)
    if judgment is None:
        return Decision(account.account_id, "REVIEW", score, "low", "Missing or invalid model annotation; verify manually.", True)
    confidence, rationale = judgment
    if confidence == "low":
        return Decision(account.account_id, "REVIEW", score, confidence, "Low model confidence; verify source evidence.", True)
    if account.business_fit < 4:
        priority = "REJECT"
        reason = "Insufficient business fit."
    elif account.business_fit >= 7 and account.visual_gap >= 6 and account.complexity >= 6:
        priority = "HIGH"
        reason = "All priority thresholds met; human approval required before outreach."
    elif score >= 5:
        priority = "MEDIUM"
        reason = "Some opportunity signals; check fit and scope."
    else:
        priority = "LOW"
        reason = "Limited opportunity signals."
    # Do not reproduce arbitrary model text in the output. A valid annotation
    # is only a confidence signal. No decision triggers outreach or a payment.
    return Decision(account.account_id, priority, score, confidence, reason, True)


def process(rows: list[dict[str, str]], annotations: dict[str, Any]) -> list[Decision]:
    seen: set[str] = set()
    decisions: list[Decision] = []
    for index, row in enumerate(rows, 1):
        raw_id = row.get("account_id")
        candidate = raw_id.strip() if isinstance(raw_id, str) else ""
        label = candidate if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", candidate) else f"row-{index}"
        try:
            account = parse_account(row)
            if account.account_id in seen:
                raise ValueError("duplicate account_id")
            seen.add(account.account_id)
            decisions.append(decide(account, annotations.get(account.account_id)))
        except (ValueError, TypeError, AttributeError) as error:
            # Do not expose untrusted payloads in the audit output.
            reason = "Duplicate identifier." if str(error) == "duplicate account_id" else "Invalid input; inspect source record."
            decisions.append(Decision(label, "REVIEW", None, "low", reason, True))
    return decisions


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--annotations", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with args.input.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not set(FIELDS).issubset(reader.fieldnames):
            parser.error("input CSV is missing required columns")
        rows = list(reader)
    try:
        annotations = json.loads(args.annotations.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        # An unavailable upstream model must never silently authorize a decision.
        annotations = {}
    if not isinstance(annotations, dict):
        annotations = {}
    decisions = process(rows, annotations)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(Decision.__dataclass_fields__), lineterminator="\n")
        writer.writeheader()
        writer.writerows(asdict(item) for item in decisions)
    print(f"Reviewed {len(decisions)} records; {sum(d.review_required for d in decisions)} require human approval. Output: {args.output}")


if __name__ == "__main__":
    main()
