from __future__ import annotations

import csv
from dataclasses import dataclass, replace
from decimal import Decimal, InvalidOperation
from pathlib import Path


@dataclass(frozen=True)
class Transaction:
    reference: str
    amount: Decimal
    currency: str


@dataclass(frozen=True)
class ExceptionCase:
    reference: str
    reason: str
    statement: tuple[Transaction, ...]
    ledger: tuple[Transaction, ...]
    status: str = "pending_review"
    reviewer: str | None = None
    note: str | None = None


@dataclass(frozen=True)
class Reconciliation:
    matched_references: tuple[str, ...]
    exceptions: tuple[ExceptionCase, ...]


def load_transactions(path: str | Path) -> list[Transaction]:
    result = []
    with Path(path).open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or not {"reference", "amount", "currency"}.issubset(reader.fieldnames):
            raise ValueError("CSV requires reference, amount and currency columns")
        for line, row in enumerate(reader, start=2):
            try:
                reference = row["reference"].strip()
                currency = row["currency"].strip().upper()
                amount = Decimal(row["amount"].strip())
                if not reference or not currency.isalpha() or len(currency) != 3 or not amount.is_finite():
                    raise ValueError
            except (ValueError, InvalidOperation, AttributeError) as exc:
                raise ValueError(f"Invalid transaction on CSV line {line}") from exc
            result.append(Transaction(reference, amount, currency))
    return result


def reconcile(statement: list[Transaction], ledger: list[Transaction]) -> Reconciliation:
    def group(entries: list[Transaction]) -> dict[str, list[Transaction]]:
        groups: dict[str, list[Transaction]] = {}
        for entry in entries:
            groups.setdefault(entry.reference, []).append(entry)
        return groups

    statements, ledgers = group(statement), group(ledger)
    matches, exceptions = [], []
    for reference in sorted(statements.keys() | ledgers.keys()):
        s = tuple(statements.get(reference, []))
        l = tuple(ledgers.get(reference, []))
        if len(s) > 1 or len(l) > 1:
            reason = "duplicate_reference"
        elif not s:
            reason = "missing_from_statement"
        elif not l:
            reason = "missing_from_ledger"
        elif s[0].currency != l[0].currency:
            reason = "currency_mismatch"
        elif s[0].amount != l[0].amount:
            reason = "amount_mismatch"
        else:
            matches.append(reference)
            continue
        exceptions.append(ExceptionCase(reference, reason, s, l))
    return Reconciliation(tuple(matches), tuple(exceptions))


def review_exception(case: ExceptionCase, decision: str, reviewer: str, note: str) -> ExceptionCase:
    """Return a reviewed case. Never changes either ledger or initiates payments."""
    if case.status != "pending_review":
        raise ValueError("Case already reviewed")
    if decision not in {"approved", "rejected"}:
        raise ValueError("Decision must be approved or rejected")
    if not reviewer.strip() or not note.strip():
        raise ValueError("Reviewer and note are required")
    return replace(case, status=decision, reviewer=reviewer.strip(), note=note.strip())


import argparse
import json
from dataclasses import asdict



def main() -> None:
    parser = argparse.ArgumentParser(description="Reconcile a synthetic bank statement against a ledger.")
    parser.add_argument("statement")
    parser.add_argument("ledger")
    args = parser.parse_args()
    report = reconcile(load_transactions(args.statement), load_transactions(args.ledger))
    print(json.dumps(asdict(report), default=str, indent=2))


if __name__ == "__main__":
    main()
