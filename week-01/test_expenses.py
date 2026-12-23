import json
import tempfile
import unittest
from pathlib import Path

from expenses import (
    build_summary,
    category_totals,
    expenses_needing_approval,
    format_rupees,
    load_expenses,
)


class ExpenseReportTests(unittest.TestCase):
    def test_loads_file_and_totals_categories_added_later(self) -> None:
        expenses = [
            {"item": "Coffee", "category": "Supplies", "amount": 100},
            {"item": "Tea", "category": "New category", "amount": 200},
            {"item": "Cups", "category": "Supplies", "amount": 50},
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "expenses.json"
            path.write_text(json.dumps(expenses), encoding="utf-8")

            loaded = load_expenses(path)

        self.assertEqual(
            category_totals(loaded), {"Supplies": 150, "New category": 200}
        )
        self.assertEqual(
            build_summary(loaded),
            {
                "expense_count": 3,
                "total": 350,
                "by_category": {"Supplies": 150, "New category": 200},
            },
        )

    def test_approval_limit_is_strict_and_rupees_are_formatted(self) -> None:
        expenses = [
            {"item": "At limit", "category": "Supplies", "amount": 25_000},
            {"item": "Over limit", "category": "Equipment", "amount": 25_001},
        ]

        self.assertEqual(
            [expense["item"] for expense in expenses_needing_approval(expenses)],
            ["Over limit"],
        )
        self.assertEqual(
            [expense["item"] for expense in expenses_needing_approval(expenses, 10_000)],
            ["At limit", "Over limit"],
        )
        self.assertEqual(format_rupees(1_250_000), "Rs 1,250,000")


if __name__ == "__main__":
    unittest.main()
