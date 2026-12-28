import uuid
from typing import Iterator
from datetime import datetime
from budget_app.models import Transaction, Category, Budget
from budget_app.repository import FileRepository

class TransactionService:

    #의존성주입
    def __init__(self, repository: FileRepository):
        self.repository = repository
        

    #날짜검증
    def validate_date(self, date: str) -> bool:
        try:
            datetime.strptime(date, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    #타입검증
    def validate_type(self, transaction_type: str) -> bool:
        return transaction_type in ("income", "expense")

    #금액검증
    def validate_amount(self, amount: int) -> bool:
        return isinstance(amount, int) and not isinstance(amount, bool) and amount > 0

    #카테고리검증
    def validate_category(self, category_name: str) -> bool:
        return self.repository.category_exists(category_name)

    #거래입력검증
    def validate_transaction(
            self,
            date: str,
            transaction_type: str,
            amount: int,
            category_name: str
    ) -> bool:

        if not self.validate_date(date):
            return False

        if not self.validate_type(transaction_type):
            return False

        if not self.validate_amount(amount):
            return False

        if not self.validate_category(category_name):
            return False

        return True

    #거래id자동생성
    def generate_transaction_id(self) -> str:
        return f"TX-{uuid.uuid4()}"


    #거래 저장
    def add_transaction(
            self,
            date: str,
            transaction_type: str,
            amount: int,
            category_name: str,
            memo: str = "",
            tags: list[str] | None = None
    ) -> Transaction | None:

        if not self.validate_transaction(
            date,
            transaction_type,
            amount,
            category_name
        ):
            return None

        transaction = Transaction(
            id= self.generate_transaction_id(),
            type= transaction_type,
            date= date,
            amount= amount,
            category= category_name,
            memo= memo,
            tags= tags if tags is not None else []

        )

        if not self.repository.save_transaction(transaction):
            return None

        return transaction

    #거래 수정
    def update_transaction(
            self,
            transaction_id: str,
            date: str,
            transaction_type: str,
            amount: int,
            category_name: str,
            memo: str = "",
            tags: list[str] | None = None
    ) -> Transaction | None:

        transaction = self.repository.get_transaction(transaction_id)

        if transaction is None:
            return None

        if not self.validate_transaction(
            date,
            transaction_type,
            amount,
            category_name
        ):
            return None

        transaction.date = date
        transaction.type = transaction_type
        transaction.amount = amount
        transaction.category = category_name
        transaction.memo = memo
        transaction.tags = tags if tags is not None else []

        if not self.repository.update_transaction(transaction):
            return None

        return transaction

    #거래 삭제
    def delete_transaction(self, transaction_id: str) -> bool:
        transaction = self.repository.get_transaction(transaction_id)

        if transaction is None:
            return False

        return self.repository.delete_transaction(transaction_id)

        


class CategoryService:

    #의존성주입
    def __init__(self, repository: FileRepository):
        self.repository = repository

    #카테고리 추가
    def add_category(self, name: str) -> bool:
        if not name.strip():
            return False

        category = Category(name=name)

        return self.repository.save_category(category)

    #카테고리 조회
    def list_categories(self) -> list[Category]:
        return list(self.repository.load_categories())

    #카테고리 삭제
    def remove_category(self, name: str) -> bool:

        for transaction in self.repository.load_transactions():
            if transaction.category == name:
                return False

        return self.repository.delete_category(name)



class BudgetService:

    #의존성주입
    def __init__(self, repository: FileRepository):
        self.repository = repository


    #예산 저장
    def set_budget(self, month: str, amount: int) -> bool:
        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            return False

        if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
            return False

        budget = Budget(
            month=month,
            amount=amount
        )

        self.repository.save_budget(budget)

        return True

    #예산특정월 조회
    def get_budget(self, month: str) -> Budget | None:
        return self.repository.get_budget(month)


class SummaryService:

    #의존성주입
    def __init__(self, repository: FileRepository):
        self.repository = repository

    #특정월거래 조회
    def get_month_transactions(self, month: str) -> Iterator[Transaction]:
        for transaction in self.repository.load_transactions():
            if transaction.date.startswith(month):
                yield transaction

    #월별 총수입과 총지출 추출
    def calculate_totals(self, month: str) -> tuple[int, int]: #반환값 두개
        total_income = 0
        total_expense = 0

        for transaction in self.get_month_transactions(month):
            if transaction.type == "income":
                total_income += transaction.amount

            elif transaction.type == "expense":
                total_expense += transaction.amount

        return total_income, total_expense

    #잔액 = 총수입 - 총지출
    def calculate_balance(self, month: str) -> int:
        income, expense = self.calculate_totals(month)

        return income - expense

    #카테고리별 총지출 추출
    def calculate_category_expenses(self, month: str) -> dict[str, int]:
        category_totals = {}

        for transaction in self.get_month_transactions(month):
            if transaction.type == "expense":
                category = transaction.category

                if category not in category_totals:
                    category_totals[category] = 0

                category_totals[category] += transaction.amount

        return category_totals

    #카테고리별 지출 TOP N
    def get_top_categories(
            self,
            month: str,
            top_n: int
    ) -> list[tuple[str, int]]:

        category_totals = self.calculate_category_expenses(month)

        sorted_categories = sorted(
            category_totals.items(), #딕셔너리 -> 튜플
            key=lambda item: item[1], #튜플 두번째기준
            reverse=True
        )

        return sorted_categories[:top_n]


    #월별요약결과
    def get_summary(self, month: str, top_n: int = 3) -> dict:
        income, expense = self.calculate_totals(month)

        budget = self.repository.get_budget(month)

        has_data = any(self.get_month_transactions(month))

        budget_usage_rate = None
        budget_exceeded = False

        if budget is not None:
            budget_usage_rate = expense / budget.amount * 100
            budget_exceeded = expense > budget.amount

        return {
            "month": month,
            "has_data": has_data,
            "income": income,
            "expense": expense,
            "balance": income - expense,
            "top_categories": self.get_top_categories(month, top_n),
            "budget_amount": budget.amount if budget else None,
            "budget_usage_rate": budget_usage_rate,
            "budget_exceeded": budget_exceeded
        }

    #