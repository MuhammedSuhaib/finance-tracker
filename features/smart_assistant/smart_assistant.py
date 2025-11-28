import random
from datetime import datetime, timedelta
import calendar
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from features.transactions.transactions import _get_transactions
from features.budgets.budgets import _get_budgets

console = Console()

def _get_alerts():
    """Generates a list of financial alerts."""
    transactions = _get_transactions()
    budgets = _get_budgets()
    now = datetime.now()
    current_month = now.strftime("%Y-%m")
    
    alerts = []

    # Budget warnings (>80% used)
    if budgets:
        for category, budget_amount in budgets.items():
            spent = sum(
                t["amount"] for t in transactions 
                if t["type"] == "expense" 
                and t["category"] == category 
                and t["date"].startswith(current_month)
            )
            utilization = (spent / budget_amount) * 100 if budget_amount > 0 else 0
            if utilization > 80:
                alerts.append(f"[yellow]Budget Warning:[/yellow] You have used {utilization:.0f}% of your {category} budget.")

    # Large transaction alerts
    current_month_income = sum(t["amount"] for t in transactions if t["type"] == "income" and t["date"].startswith(current_month))
    if current_month_income > 0:
        large_transaction_threshold = current_month_income * 0.2 # 20% of monthly income
        for t in transactions:
            if t["type"] == "expense" and t["amount"] > large_transaction_threshold:
                alerts.append(f"[yellow]Large Transaction:[/yellow] A transaction of {t['amount']/100:.2f} for {t['description']} was recorded.")

    return alerts


def show_daily_financial_check():
    """Displays a smart daily financial check-up."""
    transactions = _get_transactions()
    budgets = _get_budgets()
    now = datetime.now()
    today_str = now.strftime("%Y-%m-%d")
    
    todays_spending = sum(
        t["amount"] for t in transactions 
        if t["type"] == "expense" and t["date"] == today_str
    )

    total_budget = sum(budgets.values()) if budgets else 0
    days_in_month = calendar.monthrange(now.year, now.month)[1]
    daily_budget = total_budget / days_in_month if total_budget > 0 else 0
    
    remaining_daily_budget = daily_budget - todays_spending

    alerts = _get_alerts()
    
    # Quick Tip
    tips = [
        "Review your subscriptions for potential savings.",
        "Try a 'no-spend' day once a week.",
        "Set a specific savings goal to stay motivated.",
        "Use cash for small purchases to better track spending.",
        "Automate your savings transfers each month.",
    ]
    quick_tip = random.choice(tips)

    console.print(Panel(f"[bold green]📊 Daily Financial Check ({today_str})[/bold green]"))
    
    console.print(f"Today's Spending: [bold red]{todays_spending / 100:.2f}[/bold red]")
    if daily_budget > 0:
        console.print(f"Daily Budget: {daily_budget / 100:.2f}")
        
        style = "green" if remaining_daily_budget >= 0 else "red"
        console.print(f"Remaining: [{style}]{remaining_daily_budget / 100:.2f}[/{style}]")

    if alerts:
        console.print("\n[bold]⚠️ Alerts:[/bold]")
        for alert in alerts:
            console.print(f"• {alert}")
            
    console.print(f"\n[bold]💡 Tip of the day:[/bold] {quick_tip}")


def show_smart_recommendations():
    """Generates and displays smart financial recommendations."""
    transactions = _get_transactions()
    budgets = _get_budgets()
    now = datetime.now()
    current_month = now.strftime("%Y-%m")

    recommendations = []

    # Rule: No budgets set
    if not budgets:
        recommendations.append("Set monthly budgets for expense categories to gain better control over your spending.")

    # Rule: Overspending categories
    if budgets:
        for category, budget_amount in budgets.items():
            spent = sum(
                t["amount"] for t in transactions 
                if t["type"] == "expense" 
                and t["category"] == category 
                and t["date"].startswith(current_month)
            )
            if spent > budget_amount:
                recommendations.append(f"You've overspent in the {category} category. Review your spending or adjust the budget.")

    # Rule: Low savings rate
    total_income = sum(t["amount"] for t in transactions if t["type"] == "income" and t["date"].startswith(current_month))
    total_expenses = sum(t["amount"] for t in transactions if t["type"] == "expense" and t["date"].startswith(current_month))
    savings = total_income - total_expenses
    savings_rate = (savings / total_income) * 100 if total_income > 0 else 0

    if savings_rate < 10 and total_income > 0:
        recommendations.append("Your savings rate is low. Try the 50/30/20 rule: 50% for needs, 30% for wants, and 20% for savings.")

    # Rule: Good performance
    if savings_rate > 20 and budgets and all(
        sum(t["amount"] for t in transactions if t["type"] == "expense" and t["category"] == cat and t["date"].startswith(current_month)) <= b 
        for cat, b in budgets.items()
    ):
        recommendations.append("You are doing great with your savings and budgeting! Consider increasing your savings or investment goals.")

    console.print(Panel("[bold blue]🤖 Smart Recommendations[/bold blue]"))
    if recommendations:
        for rec in recommendations:
            console.print(f"• {rec}")
    else:
        console.print("No specific recommendations at this time. Keep up the good work!")


def show_smart_assistant_menu():
    """Displays the smart assistant sub-menu."""
    import questionary

    while True:
        choice = questionary.select(
            "Smart Assistant",
            choices=[
                "Daily Financial Check",
                "Smart Recommendations",
                "Back to Main Menu",
            ]
        ).ask()

        if choice == "Daily Financial Check":
            show_daily_financial_check()
        elif choice == "Smart Recommendations":
            show_smart_recommendations()
        elif choice == "Back to Main Menu" or choice is None:
            break
