from budget_app.models import Transaction, Category
from budget_app.services import TransactionService, CategoryService, BudgetService, SummaryService, TransactionListService,TransactionSearchService, ExportService, ImportService
from budget_app.repository import FileRepository

def main():
    repository = FileRepository()
    transaction_service = TransactionService(repository)
    import_service = ImportService(transaction_service)

    imported, skipped = import_service.import_transactions("export.csv")

    print(f"가져오기 성공: {imported}건")
    print(f"가져오기 건너뜀: {skipped}건")


if __name__=="__main__":
    main()