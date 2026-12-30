"""Aggregate-only CSV quality report for a salary survey (public synthetic demo)."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path


def parse_salary(value: str | None) -> Decimal | None:
    if not isinstance(value, str):
        return None
    value = value.strip().replace("\u00a0", " ")
    if not value:
        return None
    # Deliberately accept one decimal separator, not ambiguous grouped values.
    if not re.fullmatch(r"[0-9]+(?:[.,][0-9]{1,2})?", value):
        raise ValueError("unrecognized salary format")
    try:
        amount = Decimal(value.replace(",", "."))
    except InvalidOperation as error:
        raise ValueError("invalid salary") from error
    if amount <= 0:
        raise ValueError("nonpositive salary")
    return amount


def assess(path: Path, salary_column: str, age_column: str) -> dict:
    raw_hash = hashlib.sha256()
    with path.open("rb") as raw:
        for chunk in iter(lambda: raw.read(65536), b""):
            raw_hash.update(chunk)
    missing: Counter[str] = Counter()
    rows = duplicates = invalid_salary = blank_salary = invalid_age = malformed = 0
    seen: set[tuple] = set()
    with path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        headers = reader.fieldnames or []
        if len(set(headers)) != len(headers) or not {salary_column, age_column}.issubset(headers):
            raise ValueError("required columns missing or duplicate header")
        for row in reader:
            rows += 1
            if None in row or any(v is None for v in row.values()):
                malformed += 1
                continue
            raw_signature = tuple(row[h] for h in headers)
            if raw_signature in seen:
                duplicates += 1
            seen.add(raw_signature)
            for col in headers:
                if not row[col].strip():
                    missing[col] += 1
            try:
                if parse_salary(row[salary_column]) is None:
                    blank_salary += 1
            except ValueError:
                invalid_salary += 1
            try:
                age = int(row[age_column])
                if not 16 <= age <= 100:
                    invalid_age += 1
            except ValueError:
                invalid_age += 1
    return {
        "source_sha256": raw_hash.hexdigest(), "rows": rows, "columns": len(headers),
        "malformed_rows": malformed, "exact_duplicate_rows": duplicates,
        "missing_by_column": {h: missing[h] for h in headers},
        "salary_missing": blank_salary, "salary_invalid_format_or_nonpositive": invalid_salary,
        "age_invalid_or_missing": invalid_age,
        "notes": ["Exact duplicates are records, not necessarily repeat respondents.",
                  "Missing values need domain interpretation; no rows were changed or deleted.",
                  "Salary validation accepts simple decimal dot/comma formats; ambiguous grouping is flagged."],
    }


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", required=True, type=Path)
    p.add_argument("--salary-column", default="salary_usd")
    p.add_argument("--age-column", default="age")
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    if args.input.resolve() == args.output.resolve():
        p.error("output must not overwrite the source CSV")
    report = assess(args.input, args.salary_column, args.age_column)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Checked {report['rows']} rows and {report['columns']} columns (aggregate-only report).")


if __name__ == "__main__":
    main()
