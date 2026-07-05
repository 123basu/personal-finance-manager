from pathlib import Path
import sqlite3
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "expense_tracker.db"


def get_connection() -> sqlite3.Connection:
    DATA_DIR.mkdir(exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                description TEXT,
                expense_date TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS fixed_expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                due_day INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS fund_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_name TEXT NOT NULL,
                entry_type TEXT NOT NULL,
                amount REAL NOT NULL,
                entry_date TEXT NOT NULL,
                note TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS holdings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                instrument_type TEXT NOT NULL,
                name TEXT NOT NULL,
                quantity REAL NOT NULL,
                average_price REAL NOT NULL,
                current_price REAL NOT NULL,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS charges (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                holding_id INTEGER,
                charge_type TEXT NOT NULL,
                amount REAL NOT NULL,
                charge_date TEXT NOT NULL,
                note TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (holding_id) REFERENCES holdings (id)
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS profit_loss_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                holding_id INTEGER,
                record_type TEXT NOT NULL,
                amount REAL NOT NULL,
                record_date TEXT NOT NULL,
                note TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (holding_id) REFERENCES holdings (id)
            )
            """
        )


def add_expense(
    amount: float,
    category: str,
    description: str,
    expense_date: str,
) -> int:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO expenses (amount, category, description, expense_date)
            VALUES (?, ?, ?, ?)
            """,
            (amount, category, description, expense_date),
        )
        return int(cursor.lastrowid)


def delete_expense(expense_id: int) -> bool:
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM expenses WHERE id = ?",
            (expense_id,),
        )
        return cursor.rowcount > 0


def get_monthly_expenses(month: str) -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, amount, category, description, expense_date
            FROM expenses
            WHERE substr(expense_date, 1, 7) = ?
            ORDER BY expense_date, id
            """,
            (month,),
        ).fetchall()

    return [dict(row) for row in rows]


def get_category_totals(month: str) -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT category, SUM(amount) AS total
            FROM expenses
            WHERE substr(expense_date, 1, 7) = ?
            GROUP BY category
            ORDER BY total DESC
            """,
            (month,),
        ).fetchall()

    return [dict(row) for row in rows]


def add_fixed_expense(
    name: str,
    amount: float,
    category: str,
    due_day: int,
) -> int:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO fixed_expenses (name, amount, category, due_day)
            VALUES (?, ?, ?, ?)
            """,
            (name, amount, category, due_day),
        )
        return int(cursor.lastrowid)


def get_fixed_expenses() -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, name, amount, category, due_day
            FROM fixed_expenses
            ORDER BY due_day, name
            """
        ).fetchall()

    return [dict(row) for row in rows]


def delete_fixed_expense(fixed_expense_id: int) -> bool:
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM fixed_expenses WHERE id = ?",
            (fixed_expense_id,),
        )
        return cursor.rowcount > 0


def add_fund_entry(
    account_name: str,
    entry_type: str,
    amount: float,
    entry_date: str,
    note: str,
) -> int:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO fund_entries
                (account_name, entry_type, amount, entry_date, note)
            VALUES (?, ?, ?, ?, ?)
            """,
            (account_name, entry_type, amount, entry_date, note),
        )
        return int(cursor.lastrowid)


def get_fund_entries() -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, account_name, entry_type, amount, entry_date, note
            FROM fund_entries
            ORDER BY entry_date, id
            """
        ).fetchall()

    return [dict(row) for row in rows]


def delete_fund_entry(fund_entry_id: int) -> bool:
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM fund_entries WHERE id = ?",
            (fund_entry_id,),
        )
        return cursor.rowcount > 0


def add_holding(
    instrument_type: str,
    name: str,
    quantity: float,
    average_price: float,
    current_price: float,
) -> int:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO holdings
                (instrument_type, name, quantity, average_price, current_price)
            VALUES (?, ?, ?, ?, ?)
            """,
            (instrument_type, name, quantity, average_price, current_price),
        )
        return int(cursor.lastrowid)


def get_holdings() -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, instrument_type, name, quantity, average_price,
                   current_price
            FROM holdings
            ORDER BY instrument_type, name
            """
        ).fetchall()

    return [dict(row) for row in rows]


def delete_holding(holding_id: int) -> bool:
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM holdings WHERE id = ?",
            (holding_id,),
        )
        return cursor.rowcount > 0


def add_charge(
    holding_id: int | None,
    charge_type: str,
    amount: float,
    charge_date: str,
    note: str,
) -> int:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO charges
                (holding_id, charge_type, amount, charge_date, note)
            VALUES (?, ?, ?, ?, ?)
            """,
            (holding_id, charge_type, amount, charge_date, note),
        )
        return int(cursor.lastrowid)


def get_charges() -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT charges.id, charges.holding_id, holdings.name AS holding_name,
                   charges.charge_type, charges.amount, charges.charge_date,
                   charges.note
            FROM charges
            LEFT JOIN holdings ON charges.holding_id = holdings.id
            ORDER BY charges.charge_date, charges.id
            """
        ).fetchall()

    return [dict(row) for row in rows]


def delete_charge(charge_id: int) -> bool:
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM charges WHERE id = ?",
            (charge_id,),
        )
        return cursor.rowcount > 0


def add_profit_loss_record(
    holding_id: int | None,
    record_type: str,
    amount: float,
    record_date: str,
    note: str,
) -> int:
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO profit_loss_records
                (holding_id, record_type, amount, record_date, note)
            VALUES (?, ?, ?, ?, ?)
            """,
            (holding_id, record_type, amount, record_date, note),
        )
        return int(cursor.lastrowid)


def get_profit_loss_records() -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT profit_loss_records.id, profit_loss_records.holding_id,
                   holdings.name AS holding_name,
                   profit_loss_records.record_type,
                   profit_loss_records.amount,
                   profit_loss_records.record_date,
                   profit_loss_records.note
            FROM profit_loss_records
            LEFT JOIN holdings ON profit_loss_records.holding_id = holdings.id
            ORDER BY profit_loss_records.record_date, profit_loss_records.id
            """
        ).fetchall()

    return [dict(row) for row in rows]


def delete_profit_loss_record(record_id: int) -> bool:
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM profit_loss_records WHERE id = ?",
            (record_id,),
        )
        return cursor.rowcount > 0
