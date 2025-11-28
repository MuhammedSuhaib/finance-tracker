import os
from datetime import datetime
import questionary
from rich.console import Console
from rich.table import Table

from constants import EXPENSE_CATEGORIES, INCOME_CATEGORIES, TRANSACTION_FILE

console = Console()


def _get_transactions():
    """Reads transactions from the data file."""
    if not os.path.exists(TRANSACTION_FILE):
        return []
    with open(TRANSACTION_FILE, "r") as f:
        transactions = []
        for line in f:
            parts = line.strip().split(",")
            transactions.append({
                "date": parts[0],
                "type": parts[1],
                "category": parts[2],
                "description": parts[3],
                "amount": int(parts[4])
            })
    return transactions


def _save_transaction(date, type, category, description, amount):
    """Saves a transaction to the data file."""
    with open(TRANSACTION_FILE, "a") as f:
        f.write(f"{date},{type},{category},{description},{amount}\n")


def add_expense():
    """Adds an expense transaction."""
    console.print("[bold red]Add Expense[/bold red]")
    amount_str = questionary.text("Amount:").ask()
    try:
        amount = int(float(amount_str) * 100)
        if amount <= 0:
            console.print("[red]Amount must be positive.[/red]")
            return
    except ValueError:
        console.print("[red]Invalid amount.[/red]")
        return

    category = questionary.select(
        "Category:",
        choices=EXPENSE_CATEGORIES
    ).ask()

    description = questionary.text("Description:").ask()

    date_str = questionary.text(
        "Date (YYYY-MM-DD):",
        default=datetime.now().strftime("%Y-%m-%d")
    ).ask()

    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        console.print("[red]Invalid date format.[/red]")
        return

    _save_transaction(date_str, "expense", category, description, amount)
    console.print("[green]Expense added successfully![/green]")


def add_income():
    """Adds an income transaction."""
    console.print("[bold green]Add Income[/bold green]")
    amount_str = questionary.text("Amount:").ask()
    try:
        amount = int(float(amount_str) * 100)
        if amount <= 0:
            console.print("[red]Amount must be positive.[/red]")
            return
    except ValueError:
        console.print("[red]Invalid amount.[/red]")
        return

    category = questionary.select(
        "Category:",
        choices=INCOME_CATEGORIES
    ).ask()

    description = questionary.text("Description:").ask()

    date_str = questionary.text(
        "Date (YYYY-MM-DD):",
        default=datetime.now().strftime("%Y-%m-%d")
    ).ask()

    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        console.print("[red]Invalid date format.[/red]")
        return

    _save_transaction(date_str, "income", category, description, amount)
    console.print("[green]Income added successfully![/green]")


def list_transactions():
    """Lists all transactions."""
    transactions = _get_transactions()
    if not transactions:
        console.print("[yellow]No transactions found.[/yellow]")
        return

    table = Table(title="Transactions")
    table.add_column("Date", style="cyan")
    table.add_column("Type", style="magenta")
    table.add_column("Category", style="yellow")
    table.add_column("Description", style="blue")
    table.add_column("Amount", justify="right", style="green")

    # Sort transactions by date
    transactions.sort(key=lambda t: t["date"], reverse=True)

    for t in transactions:
        amount_str = f"{t['amount'] / 100:.2f}"
        style = "red" if t["type"] == "expense" else "green"
        table.add_row(
            t["date"],
            t["type"],
            t["category"],
            t["description"],
            f"[{style}]{amount_str}[/{style}]"
        )

    console.print(table)


def show_balance():
    """Shows the balance for the current month."""
    transactions = _get_transactions()
    current_month = datetime.now().strftime("%Y-%m")
    
    monthly_transactions = [
        t for t in transactions 
        if t["date"].startswith(current_month)
    ]

    total_income = sum(t["amount"] for t in monthly_transactions if t["type"] == "income")
    total_expense = sum(t["amount"] for t in monthly_transactions if t["type"] == "expense")
    balance = total_income - total_expense

    console.print(f"Balance for {current_month}:")
    console.print(f"[green]Total Income: {total_income / 100:.2f}[/green]")
    console.print(f"[red]Total Expense: {total_expense / 100:.2f}[/red]")
    
    balance_style = "green" if balance >= 0 else "red"
    console.print(f"[{balance_style}]Balance: {balance / 100:.2f}[/{balance_style}]")
