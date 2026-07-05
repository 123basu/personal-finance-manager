from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHARTS_DIR = PROJECT_ROOT / "charts"


def create_category_chart(
    category_totals: list[dict[str, object]],
    month: str,
) -> Path | None:
    if not category_totals:
        return None

    CHARTS_DIR.mkdir(exist_ok=True)
    file_path = CHARTS_DIR / f"category_totals_{month}.png"
    categories = [str(item["category"]) for item in category_totals]
    totals = [float(item["total"]) for item in category_totals]

    plt.figure(figsize=(8, 5))
    plt.bar(categories, totals, color="#2f6f8f")
    plt.title(f"Category totals for {month}")
    plt.xlabel("Category")
    plt.ylabel("Amount")
    plt.tight_layout()
    plt.savefig(file_path)
    plt.close()

    return file_path


def create_holdings_chart(holdings: list[dict[str, object]]) -> Path | None:
    if not holdings:
        return None

    CHARTS_DIR.mkdir(exist_ok=True)
    file_path = CHARTS_DIR / "holdings_value.png"
    names = [str(item["name"]) for item in holdings]
    values = [
        float(item["quantity"]) * float(item["current_price"])
        for item in holdings
    ]

    plt.figure(figsize=(8, 5))
    plt.bar(names, values, color="#4f7f52")
    plt.title("Holdings value")
    plt.xlabel("Holding")
    plt.ylabel("Value")
    plt.tight_layout()
    plt.savefig(file_path)
    plt.close()

    return file_path
