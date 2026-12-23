import json
from pathlib import Path
from budget_app.models import Transaction, Category #딕셔너리를 객체로 변환하기 위함.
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

    # def load_transactions(self):
    #     with open(self.transactions_file, "r", encoding="utf-8") as file:
    #         for line in file:
    #             data = json.loads(line)
    #             yield data #값을 하나씩 전달하고 실행을 잠시 멈춤.
    #                        #다음 데이터 요청하면 멈췄던 위치부터 다시 실행 => 제너레이터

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

    #카테고리 저장
    def save_category(self, category: Category) -> None:
        data = {
            "name": category.name
        }

        with open(self.categories_file, "a", encoding="utf=8") as file:
            file.write(json.dumps(data, ensure_ascii=False) + "\n")


    #카테고리 조회
    def load_category(self) -> Iterator[Category]:
        with open(self.categories_file, "r", encoding="utf=8") as file:
            for line in file:
                data = json.loads(line)

                category = Category(
                    name=data["name"]
                )

                yield category