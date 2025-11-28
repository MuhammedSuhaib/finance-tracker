import questionary
from rich.console import Console

from features.transactions.transactions import add_expense, add_income, list_transactions, show_balance
from features.budgets.budgets import set_budget, view_budgets
from features.analytics.analytics import show_analytics_menu
from features.smart_assistant.smart_assistant import show_smart_assistant_menu
from features.data_management.data_management import show_data_management_menu

console = Console()


def main():
    """Main function to run the finance tracker CLI."""
    console.print("[bold cyan]Welcome to Finance Tracker![/bold cyan]")

    while True:
        choice = questionary.select(
            "What would you like to do?",
            choices=[
                "Add Expense",
                "Add Income",
                "List Transactions",
                "Show Balance",
                "Set Budget",
                "View Budgets",
                "Financial Analytics",
                "Smart Assistant",
                "Data Management",
                "Exit",
            ],
        ).ask()

        if choice == "Add Expense":
            add_expense()
        elif choice == "Add Income":
            add_income()
        elif choice == "List Transactions":
            list_transactions()
        elif choice == "Show Balance":
            show_balance()
        elif choice == "Set Budget":
            set_budget()
        elif choice == "View Budgets":
            view_budgets()
        elif choice == "Financial Analytics":
            show_analytics_menu()
        elif choice == "Smart Assistant":
            show_smart_assistant_menu()
        elif choice == "Data Management":
            show_data_management_menu()
        elif choice == "Exit" or choice is None:
            console.print("[bold cyan]Goodbye![/bold cyan]")
            break


if __name__ == "__main__":
    main()
