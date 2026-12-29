# Ledger Reconcile AI

**Status: starter prototype in development.** A financial reconciliation and exception-management project using synthetic transaction data only. The initial engine is deterministic; AI-assisted evidence summarization is planned, not implemented.

## What works now

- Load bank-statement and ledger CSVs with decimal-valued amounts.
- Match transactions by reference, currency and amount; flag missing transactions, currency/amount differences and duplicate references.
- Produce sorted, evidence-backed exception records with pending-review status.
- Support explicit approve/reject decisions with a reviewer and note; reviewed cases are immutable. This is an in-memory example and does not alter source ledgers or move funds.

## Quick start

Python 3.11+; no third-party dependencies.

```sh
python -m ledger_reconcile statement.csv ledger.csv
python -m unittest discover -v
```

The demo matches TX-001 and flags five exception records, including TX-002's amount discrepancy. All example transactions are fictional.

## Roadmap

- Store import jobs, exception state and append-only review events in PostgreSQL; enforce unique transaction IDs and idempotency.
- Add an API, role-based access, queue-backed processing, and a reviewer dashboard.
- Add an AI evidence-summary adapter with structured outputs, evaluation fixtures, and source references; no autonomous posting, payment, or approval.
- Evaluate matching performance, false positives and AI explanations against known cases using synthetic datasets.

## Scope

This is not a production financial system. It does not connect to bank accounts, post journals, execute transfers, or provide financial advice.
