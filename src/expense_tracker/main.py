from datetime import date

from database import (
    add_charge,
    add_fixed_expense,
    add_expense,
    add_fund_entry,
    add_holding,
    add_profit_loss_record,
    delete_charge,
    delete_expense,
    delete_fixed_expense,
    delete_fund_entry,
    delete_holding,
    delete_profit_loss_record,
    get_category_totals,
    get_charges,
    get_fixed_expenses,
    get_fund_entries,
    get_holdings,
    get_monthly_expenses,
    get_profit_loss_records,
    initialize_database,
)
from charts import create_category_chart, create_holdings_chart
from export import export_expenses_to_csv


def show_menu() -> None:
    print("\nExpense Tracker")
    print("1. Add expense")
    print("2. Delete expense")
    print("3. Monthly report")
    print("4. Category analysis")
    print("5. Export CSV")
    print("6. Add fixed expense")
    print("7. View fixed expenses")
    print("8. Delete fixed expense")
    print("9. Add fund or cash entry")
    print("10. View fund and cash entries")
    print("11. Delete fund or cash entry")
    print("12. Add holding")
    print("13. View holdings")
    print("14. Delete holding")
    print("15. Add brokerage or charge")
    print("16. View brokerage and charges")
    print("17. Delete brokerage or charge")
    print("18. Add profit or loss")
    print("19. View profit and loss")
    print("20. Delete profit or loss")
    print("21. Create charts")
    print("22. Exit")


def prompt_amount() -> float:
    while True:
        value = input("Amount: ").strip()

        try:
            amount = float(value)
        except ValueError:
            print("Please enter a valid number.")
            continue

        if amount <= 0:
            print("Amount must be greater than zero.")
            continue

        return amount


def prompt_required_text(label: str) -> str:
    while True:
        value = input(f"{label}: ").strip()

        if value:
            return value

        print(f"{label} cannot be empty.")


def prompt_day() -> int:
    while True:
        value = input("Due day 1-31: ").strip()

        if not value.isdigit():
            print("Please enter a valid day.")
            continue

        day = int(value)

        if 1 <= day <= 31:
            return day

        print("Day must be from 1 to 31.")


def prompt_optional_id(label: str) -> int | None:
    value = input(f"{label} ID (leave blank if none): ").strip()

    if not value:
        return None

    if value.isdigit():
        return int(value)

    print("Invalid ID. Saving without linked holding.")
    return None


def prompt_expense_date() -> str:
    value = input("Date YYYY-MM-DD (leave blank for today): ").strip()

    if value:
        return value

    return date.today().isoformat()


def prompt_month() -> str:
    value = input("Month YYYY-MM (leave blank for current month): ").strip()

    if value:
        return value

    return date.today().isoformat()[:7]


def add_expense_from_input() -> None:
    amount = prompt_amount()
    category = prompt_required_text("Category")
    description = input("Description: ").strip()
    expense_date = prompt_expense_date()

    expense_id = add_expense(amount, category, description, expense_date)
    print(f"Expense added with ID {expense_id}.")


def delete_expense_from_input() -> None:
    value = input("Expense ID to delete: ").strip()

    if not value.isdigit():
        print("Please enter a valid expense ID.")
        return

    was_deleted = delete_expense(int(value))

    if was_deleted:
        print("Expense deleted.")
    else:
        print("Expense not found.")


def show_monthly_report() -> None:
    month = prompt_month()
    expenses = get_monthly_expenses(month)

    if not expenses:
        print("No expenses found.")
        return

    total = sum(expense["amount"] for expense in expenses)

    print(f"\nMonthly report for {month}")
    print(f"Total: {total:.2f}")

    for expense in expenses:
        description = expense["description"] or "-"
        print(
            f'{expense["id"]}. {expense["expense_date"]} | '
            f'{expense["category"]} | {expense["amount"]:.2f} | {description}'
        )


def show_category_analysis() -> None:
    month = prompt_month()
    categories = get_category_totals(month)

    if not categories:
        print("No expenses found.")
        return

    print(f"\nCategory analysis for {month}")

    for category in categories:
        print(f'{category["category"]}: {category["total"]:.2f}')


def export_monthly_expenses() -> None:
    month = prompt_month()
    expenses = get_monthly_expenses(month)
    file_path = export_expenses_to_csv(expenses, month)

    if file_path is None:
        print("No expenses found.")
        return

    print(f"CSV exported: {file_path}")


def add_fixed_expense_from_input() -> None:
    name = prompt_required_text("Name")
    amount = prompt_amount()
    category = prompt_required_text("Category")
    due_day = prompt_day()

    fixed_expense_id = add_fixed_expense(name, amount, category, due_day)
    print(f"Fixed expense added with ID {fixed_expense_id}.")


def show_fixed_expenses() -> None:
    fixed_expenses = get_fixed_expenses()

    if not fixed_expenses:
        print("No fixed expenses found.")
        return

    for item in fixed_expenses:
        print(
            f'{item["id"]}. Day {item["due_day"]} | {item["name"]} | '
            f'{item["category"]} | {item["amount"]:.2f}'
        )


def delete_fixed_expense_from_input() -> None:
    value = input("Fixed expense ID to delete: ").strip()

    if not value.isdigit():
        print("Please enter a valid fixed expense ID.")
        return

    was_deleted = delete_fixed_expense(int(value))

    if was_deleted:
        print("Fixed expense deleted.")
    else:
        print("Fixed expense not found.")


def add_fund_entry_from_input() -> None:
    account_name = prompt_required_text("Account name")
    entry_type = prompt_required_text("Type deposit/withdrawal")
    amount = prompt_amount()
    entry_date = prompt_expense_date()
    note = input("Note: ").strip()

    fund_entry_id = add_fund_entry(
        account_name,
        entry_type,
        amount,
        entry_date,
        note,
    )
    print(f"Fund entry added with ID {fund_entry_id}.")


def show_fund_entries() -> None:
    entries = get_fund_entries()

    if not entries:
        print("No fund entries found.")
        return

    for entry in entries:
        note = entry["note"] or "-"
        print(
            f'{entry["id"]}. {entry["entry_date"]} | '
            f'{entry["account_name"]} | {entry["entry_type"]} | '
            f'{entry["amount"]:.2f} | {note}'
        )


def delete_fund_entry_from_input() -> None:
    value = input("Fund or cash entry ID to delete: ").strip()

    if not value.isdigit():
        print("Please enter a valid fund or cash entry ID.")
        return

    was_deleted = delete_fund_entry(int(value))

    if was_deleted:
        print("Fund or cash entry deleted.")
    else:
        print("Fund or cash entry not found.")


def add_holding_from_input() -> None:
    instrument_type = prompt_required_text("Instrument type")
    name = prompt_required_text("Name")
    quantity = prompt_amount()
    average_price = prompt_amount()
    current_price = prompt_amount()

    holding_id = add_holding(
        instrument_type,
        name,
        quantity,
        average_price,
        current_price,
    )
    print(f"Holding added with ID {holding_id}.")


def show_holdings() -> None:
    holdings = get_holdings()

    if not holdings:
        print("No holdings found.")
        return

    for holding in holdings:
        value = holding["quantity"] * holding["current_price"]
        print(
            f'{holding["id"]}. {holding["instrument_type"]} | '
            f'{holding["name"]} | Qty {holding["quantity"]:.2f} | '
            f'Value {value:.2f}'
        )


def delete_holding_from_input() -> None:
    value = input("Holding ID to delete: ").strip()

    if not value.isdigit():
        print("Please enter a valid holding ID.")
        return

    was_deleted = delete_holding(int(value))

    if was_deleted:
        print("Holding deleted.")
    else:
        print("Holding not found.")


def add_charge_from_input() -> None:
    holding_id = prompt_optional_id("Holding")
    charge_type = prompt_required_text("Charge type")
    amount = prompt_amount()
    charge_date = prompt_expense_date()
    note = input("Note: ").strip()

    charge_id = add_charge(holding_id, charge_type, amount, charge_date, note)
    print(f"Charge added with ID {charge_id}.")


def show_charges() -> None:
    charges = get_charges()

    if not charges:
        print("No charges found.")
        return

    for charge in charges:
        holding = charge["holding_name"] or "-"
        note = charge["note"] or "-"
        print(
            f'{charge["id"]}. {charge["charge_date"]} | {holding} | '
            f'{charge["charge_type"]} | {charge["amount"]:.2f} | {note}'
        )


def delete_charge_from_input() -> None:
    value = input("Charge ID to delete: ").strip()

    if not value.isdigit():
        print("Please enter a valid charge ID.")
        return

    was_deleted = delete_charge(int(value))

    if was_deleted:
        print("Charge deleted.")
    else:
        print("Charge not found.")


def add_profit_loss_from_input() -> None:
    holding_id = prompt_optional_id("Holding")
    record_type = prompt_required_text("Type profit/loss")
    amount = prompt_amount()
    record_date = prompt_expense_date()
    note = input("Note: ").strip()

    record_id = add_profit_loss_record(
        holding_id,
        record_type,
        amount,
        record_date,
        note,
    )
    print(f"Profit/loss record added with ID {record_id}.")


def show_profit_loss_records() -> None:
    records = get_profit_loss_records()

    if not records:
        print("No profit/loss records found.")
        return

    for record in records:
        holding = record["holding_name"] or "-"
        note = record["note"] or "-"
        print(
            f'{record["id"]}. {record["record_date"]} | {holding} | '
            f'{record["record_type"]} | {record["amount"]:.2f} | {note}'
        )


def delete_profit_loss_from_input() -> None:
    value = input("Profit/loss record ID to delete: ").strip()

    if not value.isdigit():
        print("Please enter a valid profit/loss record ID.")
        return

    was_deleted = delete_profit_loss_record(int(value))

    if was_deleted:
        print("Profit/loss record deleted.")
    else:
        print("Profit/loss record not found.")


def create_charts_from_input() -> None:
    month = prompt_month()
    category_chart = create_category_chart(get_category_totals(month), month)
    holdings_chart = create_holdings_chart(get_holdings())

    if category_chart:
        print(f"Category chart created: {category_chart}")
    else:
        print("No category data found.")

    if holdings_chart:
        print(f"Holdings chart created: {holdings_chart}")
    else:
        print("No holdings found.")


def handle_choice(choice: str) -> bool:
    if choice == "1":
        add_expense_from_input()
    elif choice == "2":
        delete_expense_from_input()
    elif choice == "3":
        show_monthly_report()
    elif choice == "4":
        show_category_analysis()
    elif choice == "5":
        export_monthly_expenses()
    elif choice == "6":
        add_fixed_expense_from_input()
    elif choice == "7":
        show_fixed_expenses()
    elif choice == "8":
        delete_fixed_expense_from_input()
    elif choice == "9":
        add_fund_entry_from_input()
    elif choice == "10":
        show_fund_entries()
    elif choice == "11":
        delete_fund_entry_from_input()
    elif choice == "12":
        add_holding_from_input()
    elif choice == "13":
        show_holdings()
    elif choice == "14":
        delete_holding_from_input()
    elif choice == "15":
        add_charge_from_input()
    elif choice == "16":
        show_charges()
    elif choice == "17":
        delete_charge_from_input()
    elif choice == "18":
        add_profit_loss_from_input()
    elif choice == "19":
        show_profit_loss_records()
    elif choice == "20":
        delete_profit_loss_from_input()
    elif choice == "21":
        create_charts_from_input()
    elif choice == "22":
        print("Goodbye.")
        return False
    else:
        print("Invalid choice. Please enter a number from 1 to 22.")

    return True


def main() -> None:
    initialize_database()

    running = True

    while running:
        show_menu()
        choice = input("Choose an option: ").strip()
        running = handle_choice(choice)


if __name__ == "__main__":
    main()
