import csv
import json
import os
import questionary
from rich.console import Console

from features.transactions.transactions import _save_transaction, _get_transactions
from constants import TRANSACTION_FILE, BUDGET_FILE

console = Console()

def export_to_csv():
    """Exports all transactions to a CSV file."""
    transactions = _get_transactions()
    if not transactions:
        console.print("[yellow]No transactions to export.[/yellow]")
        return

    file_path = "transactions_export.csv"
    with open(file_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "type", "category", "description", "amount"])
        for t in transactions:
            writer.writerow([t["date"], t["type"], t["category"], t["description"], t["amount"]])
    
    console.print(f"[green]Transactions successfully exported to {file_path}[/green]")


def export_to_json():
    """Exports all transactions to a JSON file."""
    transactions = _get_transactions()
    if not transactions:
        console.print("[yellow]No transactions to export.[/yellow]")
        return

    file_path = "transactions_export.json"
    with open(file_path, "w") as f:
        json.dump(transactions, f, indent=4)

    console.print(f"[green]Transactions successfully exported to {file_path}[/green]")


def import_from_csv():
    """Imports transactions from a CSV file."""
    file_path = questionary.text("Enter the path to the CSV file:").ask()

    if not file_path or not os.path.exists(file_path):
        console.print("[red]File not found.[/red]")
        return

    try:
        with open(file_path, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                _save_transaction(
                    row["date"],
                    row["type"],
                    row["category"],
                    row["description"],
                    int(row["amount"])
                )
        console.print("[green]Transactions imported successfully.[/green]")
    except (Exception) as e:
        console.print(f"[red]An error occurred during import: {e}[/red]")


def delete_all_data():
    """Deletes all transaction and budget data."""
    confirmed = questionary.confirm(
        "This will delete all your data. This action cannot be undone. Are you sure?",
        default=False
    ).ask()

    if confirmed:
        if os.path.exists(TRANSACTION_FILE):
            os.remove(TRANSACTION_FILE)
        if os.path.exists(BUDGET_FILE):
            os.remove(BUDGET_FILE)
        console.print("[red]All data has been deleted.[/red]")
    else:
        console.print("[yellow]Operation cancelled.[/yellow]")


def show_data_management_menu():
    """Displays the data management sub-menu."""
    while True:
        choice = questionary.select(
            "Data Management",
            choices=[
                "Export to CSV",
                "Export to JSON",
                "Import from CSV",
                "Delete All Data",
                "Back to Main Menu",
            ]
        ).ask()

        if choice == "Export to CSV":
            export_to_csv()
        elif choice == "Export to JSON":
            export_to_json()
        elif choice == "Import from CSV":
            import_from_csv()
        elif choice == "Delete All Data":
            delete_all_data()
        elif choice == "Back to Main Menu" or choice is None:
            break
