import json
from pathlib import Path
from budget_app.models import Transaction, Category, Budget #딕셔너리를 객체로 변환하기 위함.
from typing import Iterator
from datetime import datetime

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
    def save_transaction(self, transaction: Transaction) -> bool:
        if self.transaction_exists(transaction.id):
            return False
        
        transactions = list(self.load_transactions())

        transactions.append(transaction)

        transactions.sort(
            key=lambda item: (item.date, item.created_at),
            reverse=True
        )

        self._write_transactions(transactions)

        return True

    #여러거래객체 저장(CSV저장시)
    def save_transactions(self, new_transasction: list[Transaction]) -> bool:
        transactions = list(self.load_transactions())

        existing_ids = {
            transaction.id
            for transaction in transactions
        }

        new_ids = set()

        for transaction in new_transasction:
            if transaction.id in existing_ids or transaction.id in new_ids:
                return False

            new_ids.add(transaction.id)

        transactions.extend(new_transasction)

        transactions.sort(
            key=lambda item: (item.date, item.created_at),
            reverse=True
        )

        self._write_transactions(transactions)

        return True

    #거래객체 조회
    def load_transactions(self) -> Iterator[Transaction]: #객체를 하나씩 꺼낼 수 있는 반복자
        with open(self.transactions_file, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                try:
                    transaction = self._parse_transaction(line)
                    yield transaction

                except (json.JSONDecodeError, KeyError, TypeError) as error:
                    print(
                        f"[오류] {line_number}번째 거래 데이터를 읽을 수 없습니다: {error}"
                    )
                    continue

    #return 대신 yield
    #값을 하나씩 전달하고 실행을 잠시 멈춤.
    #다음 데이터 요청하면 멈췄던 위치부터 다시 실행 => 제너레이터

                    
    #json을 거래객체로 변환하는 공통함수
    def _parse_transaction(self, line: str) -> Transaction:
        data = json.loads(line)

        return Transaction(
            id=data["id"],
            type=data["type"],
            date=data["date"],
            amount=data["amount"],
            category=data["category"],
            memo=data["memo"],
            tags=data["tags"],
            created_at=data.get("created_at") or datetime.now().isoformat()
        )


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


    #거래객체 저장, 수정, 삭제 시 임시파일 생성(수정, 저장 공통 메서드)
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
                    "tags": transaction.tags,
                    "created_at": transaction.created_at
                }

                file.write(json.dumps(data, ensure_ascii=False) + "\n")

        temporary_file.replace(self.transactions_file)


    #거래객체 수정
    def update_transaction(self, updated_transaction: Transaction) -> bool:
        transactions = list(self.load_transactions())

        for index, transaction in enumerate(transactions):
            if transaction.id == updated_transaction.id:
                transactions[index] = updated_transaction

                transactions.sort(
                    key=lambda item: (item.date, item.created_at),
                    reverse=True
                )

                self._write_transactions(transactions)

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

        self._write_transactions(filtered_transactions)

        return True

   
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
        with open(self.categories_file, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                try:
                    data = json.loads(line)

                    category = Category(
                        name=data["name"]
                    )

                    yield category

                except (json.JSONDecodeError, KeyError, TypeError) as error:
                    print(
                        f"[오류] {line_number}번째 카테고리 데이터를 읽을 수 없습니다: {error}"
                    )
                    continue

    #카테고리 중복검사
    def category_exists(self, name: str) -> bool:
        for category in self.load_categories():
            if category.name == name:
                return True

        return False

    #카테고리 삭제
    def delete_category(self, name: str) -> bool:
        categories = list(self.load_categories())

        filtered_categories = [
            category
            for category in categories
            if category.name != name
        ]

        if len(categories) == len(filtered_categories):
            return False

        temporary_file = self.categories_file.with_name(
            self.categories_file.name + ".tmp"
        )

        with open(temporary_file, "w", encoding="utf-8") as file:
            for category in filtered_categories:
                data = {"name": category.name}
                file.write(json.dumps(data, ensure_ascii=False) + "\n")

        temporary_file.replace(self.categories_file)

        return True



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
            for line_number, line in enumerate(file, start=1):
                try:
                    data = json.loads(line)

                    budget = Budget(
                        month=data["month"],
                        amount=data["amount"]
                    )

                    yield budget
                except (json.JSONDecodeError, KeyError, TypeError) as error:
                    print(
                        f"[오류] {line_number}번째 예산 데이터를 읽을 수 없습니다: {error}"
                    )
                    continue

    #예산 특정 월 조회
    def get_budget(self, month:str) -> Budget | None:
        for budget in self.load_budgets():
            if budget.month == month:
                return budget

        return None