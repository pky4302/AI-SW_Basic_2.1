from budget_app.models import Transaction, Category
from budget_app.services import TransactionService, CategoryService, BudgetService
from budget_app.repository import FileRepository

def main():
    repository = FileRepository()
    service = CategoryService(repository)


    service = BudgetService(repository)

    # 예산 설정
    result = service.set_budget("2026-12", 500000)

    print("예산 설정 결과:", result)

    # 예산 조회
    budget = service.get_budget("2026-12")

    if budget:
        print(f"{budget.month} 예산: {budget.amount}원")
    else:
        print("설정된 예산이 없습니다.")
    
if __name__=="__main__":
    main()