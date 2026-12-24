import json
from pathlib import Path
from budget_app.models import Transaction, Category, Budget #딕셔너리를 객체로 변환하기 위함.
from typing import Iterator

class FileRepository:

    #저장소경로로 파일만들기
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)

        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.transactions_file = self.data_dir / "transactions.jsonl"
        self.categories_file = self.data_dir / "categories.jsonl"
        self.budgets_file = self.data_dir / "budgets.jsonl"

        self.transactions_file.touch(exist_ok=True)
        self.categories_file.touch(exist_ok=True)
        self.budgets_file.touch(exist_ok=True)

    #거래객체 저장
    def save_transaction(self, transaction: Transaction) -> None: #함수반환값없음
        if self.transaction_exists(transaction.id):
            return False
        
        data = {
            "id": transaction.id,
            "type": transaction.type,
            "date": transaction.date,
            "amount": transaction.amount,
            "category": transaction.category,
            "memo": transaction.memo,
            "tags": transaction.tags
        }

        with open(self.transactions_file, "a", encoding="utf-8") as file:
            file.write(json.dumps(data, ensure_ascii=False) + "\n")

        return True

    #거래객체 조회
    def load_transactions(self) -> Iterator[Transaction]: #객체를 하나씩 꺼낼 수 있는 반복자
        with open(self.transactions_file, "r", encoding="utf-8") as file:
            for line in file:
                data = json.loads(line)

                transaction = Transaction(  #객체변환
                    id=data["id"],
                    type=data["type"],
                    date=data["date"],
                    amount=data["amount"],
                    category=data["category"],
                    memo=data["memo"],
                    tags=data["tags"]
                )

                yield transaction

    #return 대신 yield
    #값을 하나씩 전달하고 실행을 잠시 멈춤.
    #다음 데이터 요청하면 멈췄던 위치부터 다시 실행 => 제너레이터

    #거래상세조회
    def get_transaction(self, transaction_id: str) -> Transaction | None:
        for transaction in self.load_transactions():
            if transaction.id == transaction_id:
                return transaction

        return None

    #거래객체 id 중복검사
    def transaction_exists(self, transaction_id: str) -> bool:
        for transaction in self.load_transactions():
            if transaction.id == transaction_id:
                return True

        return False

    #거래객체 수정
    def update_transaction(self, updated_transaction: Transaction) -> bool:
        transactions = list(self.load_transactions())

        for index, transaction in enumerate(transactions):
            if transaction.id == updated_transaction.id:
                transactions[index] = updated_transaction

                with open(self.transactions_file, "w", encoding="utf-8") as file:
                    for saved_transaction in transactions:
                        data = {
                            "id": saved_transaction.id,
                            "type": saved_transaction.type,
                            "date": saved_transaction.date,
                            "amount": saved_transaction.amount,
                            "category": saved_transaction.category,
                            "memo": saved_transaction.memo,
                            "tags": saved_transaction.tags
                        }
                        file.write(json.dumps(data, ensure_ascii=False) + "\n")

                return True
            
        return False


    #거래객체 삭제
    def delete_transaction(self, transaction_id: str) -> bool:
        transactions = list(self.load_transactions())

        filtered_transactions = [
            transaction
            for transaction in transactions
            if transaction.id != transaction_id
        ]

        if len(transactions) == len(filtered_transactions):
            return False

        with open(self.transactions_file, "w", encoding="utf-8") as file:
            for transaction in filtered_transactions:
                data = {
                "id": transaction.id,
                "type": transaction.type,
                "date": transaction.date,
                "amount": transaction.amount,
                "category": transaction.category,
                "memo": transaction.memo,
                "tags": transaction.tags
            }
            file.write(json.dumps(data, ensure_ascii=False) + "\n")

        return True

    #거래객체 임시저장
    def _write_transactions(self, transactions: list[Transaction]) -> None:
        temporary_file = self.transactions_file.with_name(
            self.transactions_file.name + ".tmp"
        )

        with open(temporary_file, "w", encoding="utf-8") as file:
            for transaction in transactions:
                data = {
                    "id": transaction.id,
                    "type": transaction.type,
                    "date": transaction.date,
                    "amount": transaction.amount,
                    "category": transaction.category,
                    "memo": transaction.memo,
                    "tags": transaction.tags
                }

                file.write(json.dumps(data, ensure_ascii=False) + "\n")

        temporary_file.replace(self.transactions_file)


    #카테고리 저장
    def save_category(self, category: Category) -> bool:
        if self.category_exists(category.name):
            return False
        
        data = {
            "name": category.name
        }

        with open(self.categories_file, "a", encoding="utf=8") as file:
            file.write(json.dumps(data, ensure_ascii=False) + "\n")

        return True


    #카테고리 조회
    def load_categories(self) -> Iterator[Category]:
        with open(self.categories_file, "r", encoding="utf=8") as file:
            for line in file:
                data = json.loads(line)

                category = Category(
                    name=data["name"]
                )

                yield category

    #카테고리 중복검사
    def category_exists(self, name: str) -> bool:
        for category in self.load_categories():
            if category.name == name:
                return True

        return False


    #예산 저장 (기존 예산이 있다면 수정 저장하는 구조)
    def save_budget(self, budget: Budget) -> None:
        budgets = list(self.load_budgets())

        updated = False

        for index, saved_budget in enumerate(budgets):
            if saved_budget.month == budget.month:
                budgets[index] = budget
                updated = True
                break

        if not updated:
            budgets.append(budget)

        with open(self.budgets_file, "w", encoding="utf-8") as file:
            for saved_budget in budgets:
                data = {
                    "month": saved_budget.month,
                    "amount": saved_budget.amount
                }

                file.write(json.dumps(data, ensure_ascii=False) + "\n")


    #예산 조회
    def load_budgets(self) -> Iterator[Budget]:
        with open(self.budgets_file, "r", encoding="utf-8") as file:
            for line in file:
                data = json.loads(line)

                budget = Budget(
                    month=data["month"],
                    amount=data["amount"]
                )

                yield budget

    #예산 특정 월 조회
    def get_budget(self, month:str) -> Budget | None:
        for budget in self.load_budgets():
            if budget.month == month:
                return budget

        return None