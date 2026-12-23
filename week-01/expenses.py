"""Create a monthly expense report from the cafe's JSON export."""

import json
from pathlib import Path
from typing import Any

EXPENSES_FILE = Path(__file__).with_name("expenses.json")
SUMMARY_FILE = Path(__file__).with_name("summary.json")
APPROVAL_LIMIT = 25_000


def load_expenses(path: str | Path = EXPENSES_FILE) -> list[dict[str, Any]]:
    with Path(path).open(encoding="utf-8") as file:
        expenses = json.load(file)
    if not isinstance(expenses, list):
        raise ValueError("The expenses file must contain a JSON list.")
    return expenses


def format_rupees(amount: int) -> str:
    return f"Rs {amount:,}"


def category_totals(expenses: list[dict[str, Any]]) -> dict[str, int]:
    totals: dict[str, int] = {}
    for expense in expenses:
        category = expense["category"]
        totals[category] = totals.get(category, 0) + expense["amount"]
    return totals


def expenses_needing_approval(
    expenses: list[dict[str, Any]], limit: int = APPROVAL_LIMIT
) -> list[dict[str, Any]]:
    return [expense for expense in expenses if expense["amount"] > limit]


def build_summary(expenses: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "expense_count": len(expenses),
        "total": sum(expense["amount"] for expense in expenses),
        "by_category": category_totals(expenses),
    }


def main() -> None:
    expenses = load_expenses()
    if not expenses:
        raise ValueError("The expenses file must contain at least one expense.")

    summary = build_summary(expenses)
    largest = max(expenses, key=lambda expense: expense["amount"])
    approvals = expenses_needing_approval(expenses)

    print("Cafe expense report")
    print(f"Expenses recorded: {summary['expense_count']}")
    print(f"Total spent: {format_rupees(summary['total'])}")
    print("\nBy category:")
    for category, total in summary["by_category"].items():
        print(f"  {category:<10} {format_rupees(total)}")

    print(
        f"\nLargest expense: {largest['item']} "
        f"({format_rupees(largest['amount'])})"
    )
    print(
        f"\nNeeds approval (over {format_rupees(APPROVAL_LIMIT)}): "
        f"{len(approvals)}"
    )
    for expense in approvals:
        print(f"  - {expense['item']}: {format_rupees(expense['amount'])}")

    with SUMMARY_FILE.open("w", encoding="utf-8") as file:
        json.dump(summary, file, indent=2)
        file.write("\n")


if __name__ == "__main__":
    main()
