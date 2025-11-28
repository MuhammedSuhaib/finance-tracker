import os
from datetime import datetime
import questionary
from rich.console import Console
from rich.table import Table
from rich.progress_bar import ProgressBar

from constants import BUDGET_FILE, EXPENSE_CATEGORIES
from features.transactions.transactions import _get_transactions

console = Console()


def _get_budgets():
    """Reads budgets from the data file."""
    if not os.path.exists(BUDGET_FILE):
        return {}
    with open(BUDGET_FILE, "r") as f:
        budgets = {}
        for line in f:
            parts = line.strip().split(",")
            budgets[parts[0]] = int(parts[1])
    return budgets


def _save_budget(category, amount):
    """Saves a budget to the data file."""
    budgets = _get_budgets()
    budgets[category] = amount
    with open(BUDGET_FILE, "w") as f:
        for category, amount in budgets.items():
            f.write(f"{category},{amount}\n")


def set_budget():
    """Sets a monthly budget for a category."""
    console.print("[bold blue]Set Budget[/bold blue]")
    
    category = questionary.select(
        "Select a category to budget:",
        choices=EXPENSE_CATEGORIES
    ).ask()

    if category is None:
        return

    amount_str = questionary.text(f"Enter the monthly budget for {category}:").ask()

    try:
        amount = int(float(amount_str) * 100)
        if amount <= 0:
            console.print("[red]Budget amount must be positive.[/red]")
            return
    except (ValueError, TypeError):
        console.print("[red]Invalid amount.[/red]")
        return

    _save_budget(category, amount)
    console.print(f"[green]Budget for {category} set to {amount / 100:.2f}[/green]")


def view_budgets():
    """Displays budget vs. actual spending."""
    budgets = _get_budgets()
    transactions = _get_transactions()
    
    current_month = datetime.now().strftime("%Y-%m")
    
    table = Table(title=f"Budget Status for {current_month}")
    table.add_column("Category", style="cyan")
    table.add_column("Budget", style="yellow", justify="right")
    table.add_column("Spent", style="magenta", justify="right")
    table.add_column("Remaining", style="blue", justify="right")
    table.add_column("Utilization", style="green", width=20)
    table.add_column("Status", style="white")

    total_budget = 0
    total_spent = 0

    for category, budget_amount in budgets.items():
        spent = sum(
            t["amount"] for t in transactions 
            if t["type"] == "expense" 
            and t["category"] == category 
            and t["date"].startswith(current_month)
        )
        
        remaining = budget_amount - spent
        utilization = (spent / budget_amount) * 100 if budget_amount > 0 else 0

        status = ""
        if utilization < 70:
            status = "[green]OK[/green]"
        elif 70 <= utilization <= 100:
            status = "[yellow]Warning[/yellow]"
        else:
            status = "[red]Over[/red]"

        total_budget += budget_amount
        total_spent += spent

        table.add_row(
            category,
            f"{budget_amount / 100:.2f}",
            f"{spent / 100:.2f}",
            f"{remaining / 100:.2f}",
            ProgressBar(total=100, completed=utilization, width=15),
            status
        )

    console.print(table)

    # Overall summary
    total_remaining = total_budget - total_spent
    overall_utilization = (total_spent / total_budget) * 100 if total_budget > 0 else 0

    console.print("\n[bold]Overall Summary[/bold]")
    console.print(f"Total Budget: [yellow]{total_budget / 100:.2f}[/yellow]")
    console.print(f"Total Spent: [magenta]{total_spent / 100:.2f}[/magenta]")
    console.print(f"Total Remaining: [blue]{total_remaining / 100:.2f}[/blue]")
    console.print(f"Overall Utilization: {overall_utilization:.2f}%")

    over_budget_categories = [
        category for category, budget_amount in budgets.items()
        if sum(
            t["amount"] for t in transactions 
            if t["type"] == "expense" 
            and t["category"] == category 
            and t["date"].startswith(current_month)
        ) > budget_amount
    ]

    if over_budget_categories:
        console.print("\n[bold red]Over-budget Categories:[/bold red]")
        for category in over_budget_categories:
            console.print(f"- {category}")
