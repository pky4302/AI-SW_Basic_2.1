from budget_app.models import Transaction, Category
from budget_app.services import TransactionService, CategoryService, BudgetService, SummaryService
from budget_app.repository import FileRepository

def main():
    repository = FileRepository()
    service = TransactionService(repository)

    # 삭제할 거래 조회
    transaction = next(repository.load_transactions(), None)

    if transaction is None:
        print("삭제할 거래가 없습니다.")
    else:
        result = service.delete_transaction(transaction.id)

        if result:
            print(f"삭제 성공: {transaction.id}")
        else:
            print("삭제 실패")

        # 삭제된 거래가 실제로 없는지 확인
        deleted_transaction = repository.get_transaction(transaction.id)

        if deleted_transaction is None:
            print("삭제 확인 완료")
        else:
            print("삭제 확인 실패")


    
    
if __name__=="__main__":
    main()