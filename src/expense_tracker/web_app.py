from datetime import date
from typing import Callable

import streamlit as st

from charts import create_category_chart, create_holdings_chart
from database import (
    add_charge,
    add_expense,
    add_fixed_expense,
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


DeleteFunction = Callable[[int], bool]


def show_delete_control(
    label: str,
    rows: list[dict[str, object]],
    delete_function: DeleteFunction,
) -> None:
    if not rows:
        return

    row_ids = [int(row["id"]) for row in rows]
    selected_id = st.selectbox(f"{label} ID", row_ids)
    confirmed = st.checkbox(f"Confirm delete {label.lower()}")

    if st.button(f"Delete {label}", disabled=not confirmed):
        if delete_function(selected_id):
            st.success(f"{label} deleted.")
            st.rerun()
        st.error(f"{label} not found.")


def get_holding_options() -> dict[str, int | None]:
    options: dict[str, int | None] = {"None": None}

    for holding in get_holdings():
        label = f'{holding["id"]} - {holding["name"]}'
        options[label] = int(holding["id"])

    return options


def show_expenses() -> None:
    st.header("Expenses")

    with st.form("add_expense"):
        amount = st.number_input("Amount", min_value=0.01, step=1.0)
        category = st.text_input("Category")
        description = st.text_input("Description")
        expense_date = st.date_input("Date", value=date.today())
        submitted = st.form_submit_button("Add expense")

    if submitted:
        if not category.strip():
            st.error("Category is required.")
            return

        expense_id = add_expense(
            amount,
            category.strip(),
            description.strip(),
            expense_date.isoformat(),
        )
        st.success(f"Expense added with ID {expense_id}.")

    month = st.text_input("Month", value=date.today().isoformat()[:7])
    expenses = get_monthly_expenses(month)
    categories = get_category_totals(month)

    st.subheader("Monthly report")
    st.write(f"Total: {sum(item['amount'] for item in expenses):.2f}")
    st.dataframe(expenses, use_container_width=True)
    show_delete_control("Expense", expenses, delete_expense)

    st.subheader("Category analysis")
    st.dataframe(categories, use_container_width=True)

    chart_path = create_category_chart(categories, month)
    if chart_path:
        st.image(str(chart_path))


def show_fixed_expenses() -> None:
    st.header("Fixed Monthly Expenditure")

    with st.form("add_fixed_expense"):
        name = st.text_input("Name")
        amount = st.number_input("Amount", min_value=0.01, step=1.0)
        category = st.text_input("Category")
        due_day = st.number_input("Due day", min_value=1, max_value=31)
        submitted = st.form_submit_button("Add fixed expense")

    if submitted:
        if not name.strip() or not category.strip():
            st.error("Name and category are required.")
            return

        item_id = add_fixed_expense(
            name.strip(),
            amount,
            category.strip(),
            int(due_day),
        )
        st.success(f"Fixed expense added with ID {item_id}.")

    rows = get_fixed_expenses()
    st.dataframe(rows, use_container_width=True)
    show_delete_control("Fixed expense", rows, delete_fixed_expense)


def show_funds() -> None:
    st.header("Funds & Cash")

    with st.form("add_fund_entry"):
        account_name = st.text_input("Account name")
        entry_type = st.selectbox("Type", ["deposit", "withdrawal"])
        amount = st.number_input("Amount", min_value=0.01, step=1.0)
        entry_date = st.date_input("Date", value=date.today())
        note = st.text_input("Note")
        submitted = st.form_submit_button("Add fund or cash entry")

    if submitted:
        if not account_name.strip():
            st.error("Account name is required.")
            return

        item_id = add_fund_entry(
            account_name.strip(),
            entry_type,
            amount,
            entry_date.isoformat(),
            note.strip(),
        )
        st.success(f"Fund or cash entry added with ID {item_id}.")

    rows = get_fund_entries()
    st.dataframe(rows, use_container_width=True)
    show_delete_control("Fund or cash entry", rows, delete_fund_entry)


def show_holdings() -> None:
    st.header("Holdings")

    with st.form("add_holding"):
        instrument_type = st.text_input("Instrument type")
        name = st.text_input("Name")
        quantity = st.number_input("Quantity", min_value=0.01, step=1.0)
        average_price = st.number_input(
            "Average price",
            min_value=0.01,
            step=1.0,
        )
        current_price = st.number_input(
            "Current price",
            min_value=0.01,
            step=1.0,
        )
        submitted = st.form_submit_button("Add holding")

    if submitted:
        if not instrument_type.strip() or not name.strip():
            st.error("Instrument type and name are required.")
            return

        holding_id = add_holding(
            instrument_type.strip(),
            name.strip(),
            quantity,
            average_price,
            current_price,
        )
        st.success(f"Holding added with ID {holding_id}.")

    rows = get_holdings()
    st.dataframe(rows, use_container_width=True)
    show_delete_control("Holding", rows, delete_holding)

    chart_path = create_holdings_chart(rows)
    if chart_path:
        st.image(str(chart_path))


def show_charges() -> None:
    st.header("Brokerage & Charges")
    holding_options = get_holding_options()

    with st.form("add_charge"):
        holding_label = st.selectbox("Holding", list(holding_options))
        charge_type = st.text_input("Charge type")
        amount = st.number_input("Amount", min_value=0.01, step=1.0)
        charge_date = st.date_input("Date", value=date.today())
        note = st.text_input("Note")
        submitted = st.form_submit_button("Add brokerage or charge")

    if submitted:
        if not charge_type.strip():
            st.error("Charge type is required.")
            return

        charge_id = add_charge(
            holding_options[holding_label],
            charge_type.strip(),
            amount,
            charge_date.isoformat(),
            note.strip(),
        )
        st.success(f"Charge added with ID {charge_id}.")

    rows = get_charges()
    st.dataframe(rows, use_container_width=True)
    show_delete_control("Charge", rows, delete_charge)


def show_profit_loss() -> None:
    st.header("Profit / Loss")
    holding_options = get_holding_options()

    with st.form("add_profit_loss"):
        holding_label = st.selectbox("Holding", list(holding_options))
        record_type = st.selectbox("Type", ["profit", "loss"])
        amount = st.number_input("Amount", min_value=0.01, step=1.0)
        record_date = st.date_input("Date", value=date.today())
        note = st.text_input("Note")
        submitted = st.form_submit_button("Add profit or loss")

    if submitted:
        record_id = add_profit_loss_record(
            holding_options[holding_label],
            record_type,
            amount,
            record_date.isoformat(),
            note.strip(),
        )
        st.success(f"Profit/loss record added with ID {record_id}.")

    rows = get_profit_loss_records()
    st.dataframe(rows, use_container_width=True)
    show_delete_control("Profit/loss record", rows, delete_profit_loss_record)


def main() -> None:
    initialize_database()
    st.set_page_config(page_title="Expense Tracker", layout="wide")
    st.title("Expense Tracker")

    page = st.sidebar.radio(
        "Navigation",
        [
            "Expenses",
            "Fixed Monthly Expenditure",
            "Funds & Cash",
            "Holdings",
            "Brokerage & Charges",
            "Profit / Loss",
        ],
    )

    if page == "Expenses":
        show_expenses()
    elif page == "Fixed Monthly Expenditure":
        show_fixed_expenses()
    elif page == "Funds & Cash":
        show_funds()
    elif page == "Holdings":
        show_holdings()
    elif page == "Brokerage & Charges":
        show_charges()
    elif page == "Profit / Loss":
        show_profit_loss()


if __name__ == "__main__":
    main()
