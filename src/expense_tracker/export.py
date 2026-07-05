import csv
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]
EXPORTS_DIR = PROJECT_ROOT / "exports"


def export_expenses_to_csv(
    expenses: list[dict[str, Any]],
    month: str,
) -> Path | None:
    if not expenses:
        return None

    EXPORTS_DIR.mkdir(exist_ok=True)
    file_path = EXPORTS_DIR / f"expenses_{month}.csv"
    fieldnames = ["id", "amount", "category", "description", "expense_date"]

    with file_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(expenses)

    return file_path
