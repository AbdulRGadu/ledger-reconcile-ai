import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from ledger_reconcile import load_transactions, reconcile, review_exception, Transaction


class ReconcileTests(unittest.TestCase):
    def test_fixture_classification(self):
        base = Path(__file__).resolve().parent
        result = reconcile(load_transactions(base / "statement.csv"), load_transactions(base / "ledger.csv"))
        self.assertEqual(result.matched_references, ("TX-001",))
        self.assertEqual({case.reference: case.reason for case in result.exceptions}, {
            "TX-002": "amount_mismatch",
            "TX-003": "missing_from_ledger",
            "TX-004": "missing_from_statement",
            "TX-005": "duplicate_reference",
            "TX-006": "currency_mismatch",
        })

    def test_decimal_equality(self):
        s = [Transaction("TX", Decimal("1.00"), "NGN")]
        l = [Transaction("TX", Decimal("1.0"), "NGN")]
        self.assertEqual(reconcile(s, l).matched_references, ("TX",))

    def test_review_is_immutable(self):
        case = reconcile([Transaction("TX", Decimal("1.25"), "NGN")], []).exceptions[0]
        reviewed = review_exception(case, "approved", "demo-reviewer", "Checked synthetic source")
        self.assertEqual(case.status, "pending_review")
        self.assertEqual(reviewed.status, "approved")
        self.assertEqual(reviewed.statement, case.statement)
        with self.assertRaises(ValueError):
            review_exception(reviewed, "rejected", "demo-reviewer", "duplicate")

    def test_invalid_amount_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "invalid.csv"
            file.write_text("reference,amount,currency\nTX,NaN,NGN\n")
            with self.assertRaises(ValueError):
                load_transactions(file)

    def test_missing_reviewer_is_rejected(self):
        case = reconcile([], [Transaction("TX", Decimal("12"), "NGN")]).exceptions[0]
        with self.assertRaises(ValueError):
            review_exception(case, "approved", "", "note")


if __name__ == "__main__":
    unittest.main()
