from datetime import datetime, timedelta
from collections import Counter
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from features.transactions.transactions import _get_transactions
from features.budgets.budgets import _get_budgets

console = Console()

def _get_monthly_expenses(transactions, month):
    """Helper to filter expenses for a given month (YYYY-MM)."""
    return [
        t for t in transactions
        if t["type"] == "expense" and t["date"].startswith(month)
    ]

def _get_monthly_income(transactions, month):
    """Helper to filter income for a given month (YYYY-MM)."""
    return [
        t for t in transactions
        if t["type"] == "income" and t["date"].startswith(month)
    ]

def show_spending_analysis():
    """Displays a detailed analysis of spending patterns."""
    transactions = _get_transactions()
    now = datetime.now()
    current_month = now.strftime("%Y-%m")
    
    # Last month calculation
    first_day_current_month = now.replace(day=1)
    last_month_date = first_day_current_month - timedelta(days=1)
    last_month = last_month_date.strftime("%Y-%m")

    current_month_expenses = _get_monthly_expenses(transactions, current_month)
    last_month_expenses = _get_monthly_expenses(transactions, last_month)

    if not current_month_expenses:
        console.print("[yellow]No expenses recorded for the current month.[/yellow]")
        return

    total_current_month_spending = sum(t["amount"] for t in current_month_expenses)
    total_last_month_spending = sum(t["amount"] for t in last_month_expenses)

    console.print(Panel(f"[bold cyan]Spending Analysis for {current_month}[/bold cyan]"))

    # 1. Breakdown by category (ASCII Pie Chart)
    spending_by_category = Counter(t["category"] for t in current_month_expenses)
    
    table = Table(title="Spending by Category")
    table.add_column("Category", style="cyan")
    table.add_column("Amount", style="yellow", justify="right")
    table.add_column("Percentage", style="green")

    for category, count in spending_by_category.most_common():
        amount = sum(t["amount"] for t in current_month_expenses if t["category"] == category)
        percentage = (amount / total_current_month_spending) * 100
        bar = "█" * int(percentage / 4)
        table.add_row(category, f"{amount / 100:.2f}", f"{percentage:.1f}% {bar}")
    
    console.print(table)

    # 2. Top 3 spending categories
    top_3 = spending_by_category.most_common(3)
    console.print("\n[bold]Top 3 Spending Categories:[/bold]")
    for i, (category, count) in enumerate(top_3):
        amount = sum(t["amount"] for t in current_month_expenses if t["category"] == category)
        console.print(f"{i+1}. {category}: {amount / 100:.2f}")

    # 3. Average daily expense (Burn Rate)
    days_in_month = now.day
    burn_rate = total_current_month_spending / days_in_month
    console.print(f"\n[bold]Average Daily Expense (Burn Rate):[/bold] {burn_rate / 100:.2f}")

    # 4. Comparison with last month
    console.print("\n[bold]Comparison with Last Month:[/bold]")
    if total_last_month_spending > 0:
        percentage_change = ((total_current_month_spending - total_last_month_spending) / total_last_month_spending) * 100
        if percentage_change > 0:
            console.print(f"Spending is up by [red]{percentage_change:.2f}%[/red] from last month.")
        else:
            console.print(f"Spending is down by [green]{abs(percentage_change):.2f}%[/green] from last month.")
    else:
        console.print("[yellow]No spending recorded for last month.[/yellow]")


def show_income_analysis():
    """Displays a detailed analysis of income sources."""
    transactions = _get_transactions()
    now = datetime.now()
    current_month = now.strftime("%Y-%m")

    current_month_income = _get_monthly_income(transactions, current_month)

    if not current_month_income:
        console.print("[yellow]No income recorded for the current month.[/yellow]")
        return

    total_current_month_income = sum(t["amount"] for t in current_month_income)
    
    console.print(Panel(f"[bold green]Income Analysis for {current_month}[/bold green]"))

    income_by_source = Counter(t["category"] for t in current_month_income)

    table = Table(title="Income by Source")
    table.add_column("Source", style="cyan")
    table.add_column("Amount", style="yellow", justify="right")

    for source, count in income_by_source.most_common():
        amount = sum(t["amount"] for t in current_month_income if t["category"] == source)
        table.add_row(source, f"{amount / 100:.2f}")
        
    console.print(table)
    console.print(f"\n[bold]Total Income this month:[/bold] {total_current_month_income / 100:.2f}")


def show_savings_analysis():
    """Displays a detailed analysis of savings."""
    transactions = _get_transactions()
    now = datetime.now()
    current_month = now.strftime("%Y-%m")

    current_month_income = _get_monthly_income(transactions, current_month)
    current_month_expenses = _get_monthly_expenses(transactions, current_month)

    total_income = sum(t["amount"] for t in current_month_income)
    total_expenses = sum(t["amount"] for t in current_month_expenses)
    
    savings = total_income - total_expenses
    savings_rate = (savings / total_income) * 100 if total_income > 0 else 0

    console.print(Panel(f"[bold blue]Savings Analysis for {current_month}[/bold blue]"))
    console.print(f"Monthly Savings: [bold]{savings / 100:.2f}[/bold]")
    console.print(f"Savings Rate: [bold]{savings_rate:.2f}%[/bold]")

    # Savings trend for the last 3 months
    console.print("\n[bold]Savings Trend (Last 3 Months):[/bold]")
    for i in range(3):
        month_date = now.replace(day=1) - timedelta(days=i*30)
        month = month_date.strftime("%Y-%m")
        
        month_income = sum(t["amount"] for t in _get_monthly_income(transactions, month))
        month_expenses = sum(t["amount"] for t in _get_monthly_expenses(transactions, month))
        month_savings = month_income - month_expenses
        
        console.print(f"- {month}: {month_savings / 100:.2f}")


def show_financial_health_score():
    """Calculates and displays a financial health score."""
    transactions = _get_transactions()
    budgets = _get_budgets()
    now = datetime.now()
    current_month = now.strftime("%Y-%m")

    current_month_income = _get_monthly_income(transactions, current_month)
    current_month_expenses = _get_monthly_expenses(transactions, current_month)

    total_income = sum(t["amount"] for t in current_month_income)
    total_expenses = sum(t["amount"] for t in current_month_expenses)

    # 1. Savings Rate (30 points)
    savings = total_income - total_expenses
    savings_rate = (savings / total_income) * 100 if total_income > 0 else 0
    savings_score = 0
    if savings_rate >= 20:
        savings_score = 30
    elif savings_rate >= 10:
        savings_score = 20
    elif savings_rate > 0:
        savings_score = 10

    # 2. Budget Adherence (25 points)
    budget_adherence_score = 0
    if budgets:
        total_budget = sum(budgets.values())
        budget_utilization = (total_expenses / total_budget) * 100 if total_budget > 0 else 0
        if budget_utilization <= 100:
            budget_adherence_score = 25
        elif budget_utilization <= 110:
            budget_adherence_score = 15
    
    # 3. Income vs Expenses (25 points)
    income_vs_expenses_score = 25 if total_income > total_expenses else 0

    # 4. Debt Management (20 points) - Simplified
    debt_management_score = 20 # Awarding full points as no debt is tracked

    total_score = savings_score + budget_adherence_score + income_vs_expenses_score + debt_management_score

    console.print(Panel("[bold yellow]Financial Health Score[/bold yellow]"))
    console.print(f"Your score is: [bold]{total_score}[/bold] / 100")

    # Interpretation
    if total_score >= 80:
        console.print("[green]Excellent! You are managing your finances very well.[/green]")
    elif total_score >= 60:
        console.print("[yellow]Good. There is some room for improvement.[/yellow]")
    else:
        console.print("[red]Needs Improvement. Review your spending and savings habits.[/red]")

    console.print("\n[bold]Score Breakdown:[/bold]")
    console.print(f"- Savings Rate: {savings_score}/30")
    console.print(f"- Budget Adherence: {budget_adherence_score}/25")
    console.print(f"- Income vs Expenses: {income_vs_expenses_score}/25")
    console.print(f"- Debt Management: {debt_management_score}/20")


def show_analytics_menu():
    """Displays the analytics sub-menu."""
    import questionary
    
    while True:
        choice = questionary.select(
            "Financial Analytics",
            choices=[
                "Spending Analysis",
                "Income Analysis",
                "Savings Analysis",
                "Financial Health Score",
                "Back to Main Menu",
            ]
        ).ask()

        if choice == "Spending Analysis":
            show_spending_analysis()
        elif choice == "Income Analysis":
            show_income_analysis()
        elif choice == "Savings Analysis":
            show_savings_analysis()
        elif choice == "Financial Health Score":
            show_financial_health_score()
        elif choice == "Back to Main Menu" or choice is None:
            break
