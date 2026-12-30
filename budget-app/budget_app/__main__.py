from budget_app.models import Transaction, Category
from budget_app.services import TransactionService, CategoryService, BudgetService, SummaryService, TransactionListService,TransactionSearchService, ExportService, ImportService
from budget_app.repository import FileRepository
from budget_app.cli import BudgetCLI

def main():
    cli = BudgetCLI()
    cli.run()


if __name__=="__main__":
    main()