import uuid
import csv
from typing import Iterator
from datetime import datetime
from budget_app.models import Transaction, Category, Budget
from budget_app.repository import FileRepository

class TransactionService:

    #의존성주입
    def __init__(self, repository: FileRepository):
        self.repository = repository
        

    #날짜검증
    def validate_date(self, date: str) -> None:
        if not isinstance(date, str):
            raise ValueError("날짜는 문자열이어야 합니다.")

        try:
            datetime.strptime(date, "%Y-%m-%d")
            return True
        except ValueError:
            raise ValueError("날짜 형식이 올바르지 않습니다. (YYYY-MM-DD)")

    #타입검증
    def validate_type(self, transaction_type: str) -> None:
        if not isinstance(transaction_type, str):
            raise ValueError("거래 타입은 문자열이어야 합니다.")

        if transaction_type not in ("income", "expense"):
            raise ValueError(
                "거래 타입이 올바르지 않습니다. (income/expense)"
            )

    #금액검증
    def validate_amount(self, amount: int) -> None:
        if not isinstance(amount, int) or isinstance(amount, bool):
            raise ValueError("금액은 정수로 입력해야 합니다.")

        if amount <= 0:
            raise ValueError("금액은 0보다 큰 양수여야 합니다.")

    #카테고리검증
    def validate_category(self, category_name: str) -> None:
        if not isinstance(category_name, str) or not category_name.strip():
            raise ValueError("카테고리명을 입력해야 합니다.")

        if not self.repository.category_exists(category_name):
            raise ValueError(
                f"등록되지 않은 카테고리입니다: {category_name}"
            )

    #거래입력검증
    def validate_transaction(
            self,
            date: str,
            transaction_type: str,
            amount: int,
            category_name: str,
            memo: str ="",
            tags: list[str] | None = None
    ) -> None:

        self.validate_date(date)
        self.validate_type(transaction_type)
        self.validate_amount(amount)
        self.validate_category(category_name)

        if not isinstance(memo, str):
            raise ValueError("메모는 문자열이어야 합니다.")

        if tags is not None:
            if not isinstance(tags, list):
                raise ValueError("태그는 문자열 목록이어야 합니다.")

            if not all(isinstance(tag, str) for tag in tags):
                raise ValueError("각 태그는 문자열이어야 합니다.")

       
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

        self.validate_transaction(
            date,
            transaction_type,
            amount,
            category_name,
            memo,
            tags
        )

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

    #거래 일괄 저장(CSV저장시)
    def add_transactions(
            self,
            transactions: list[Transaction]
    ) -> bool:

        for transaction in transactions:
           self.validate_transaction(
                transaction.date,
                transaction.type,
                transaction.amount,
                transaction.category,
                transaction.memo,
                transaction.tags
            )

        return self.repository.save_transactions(transactions)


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

        self.validate_transaction(
            date,
            transaction_type,
            amount,
            category_name,
            memo,
            tags
        )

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

        
    #거래상세조회
    def get_transaction(self, transaction_id: str) -> Transaction | None:
        return self.repository.get_transaction(transaction_id)

class CategoryService:

    #의존성주입
    def __init__(self, repository: FileRepository):
        self.repository = repository

    #카테고리 추가
    def add_category(self, name: str) -> bool:
        if not isinstance(name, str):
            raise ValueError("카테고리명은 문자열이어야 합니다.")

        if not name.strip():
            raise ValueError("카테고리명을 입력해야 합니다.")

        category = Category(name=name)

        return self.repository.save_category(category)

    #카테고리 조회
    def list_categories(self) -> list[Category]:
        return list(self.repository.load_categories())

    #카테고리 삭제
    def remove_category(self, name: str) -> bool:

        if not isinstance(name, str) or not name.strip():
            raise ValueError("삭제할 카테고리명을 입력해야 합니다.")

        for transaction in self.repository.load_transactions():
            if transaction.category == name:
                raise ValueError("거래에서 사용 중인 카테고리는 삭제할 수 없습니다.")

        return self.repository.delete_category(name)



class BudgetService:

    #의존성주입
    def __init__(self, repository: FileRepository):
        self.repository = repository


    #예산 저장
    def set_budget(self, month: str, amount: int) -> bool:
        if not isinstance(month, str):
            raise ValueError("예산 월은 문자열이어야 합니다.")

        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            raise ValueError("월 형식이 올바르지 않습니다. (YYYY-MM)")

        if not isinstance(amount, int) or isinstance(amount, bool):
            raise ValueError("예산 금액은 정수로 입력해야 합니다.")

        if amount <= 0:
            raise ValueError("예산 금액은 0보다 커야 합니다.")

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

        if not isinstance(month, str):
            raise ValueError("조회 월은 문자열이어야 합니다.")

        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            raise ValueError("월 형식이 올바르지 않습니다. (YYYY-MM)")

        if not isinstance(top_n, int) or isinstance(top_n, bool):
            raise ValueError("TOP N은 정수로 입력해야 합니다.")

        if top_n <= 0:
            raise ValueError("TOP N은 1 이상이어야 합니다.")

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



class TransactionListService:
    def __init__(self, repository: FileRepository):
        self.repository = repository

    def get_transactions(self, limit: int = 10) -> Iterator[Transaction]:

        if not isinstance(limit, int) or isinstance(limit, bool):
            raise ValueError("조회 개수는 정수로 입력해야 합니다.")

        if limit <= 0:
            raise ValueError("조회 개수는 1 이상이어야 합니다.")

        count = 0

        for transaction in self.repository.load_transactions():
            if count >= limit:
                break

            yield transaction
            count += 1


class TransactionSearchService:
    def __init__(self, repository: FileRepository):
        self.repository = repository

    def search_transactions(
            self,
            start_date: str | None = None,
            end_date: str | None = None,
            category: str | None = None,
            transaction_type: str | None = None,
            keyword: str | None = None,
            tag: str | None = None 
    ) -> Iterator[Transaction]:

        if start_date is not None:
            try:
                datetime.strptime(start_date, "%Y-%m-%d")
            except ValueError:
                raise ValueError("시작 날짜 형식이 올바르지 않습니다. (YYYY-MM-DD)")

        if end_date is not None:
            try:
                datetime.strptime(end_date, "%Y-%m-%d")
            except ValueError:
                raise ValueError("종료 날짜 형식이 올바르지 않습니다. (YYYY-MM-DD)")
            
        if start_date and end_date and start_date > end_date:
            raise ValueError("시작 날짜는 종료 날짜보다 늦을 수 없습니다.")

        if category is not None:
            if not self.repository.category_exists(category):
                raise ValueError(f"등록되지 않은 카테고리입니다: {category}")

        if transaction_type is not None:
            if transaction_type not in ("income", "expense"):
                raise ValueError("거래 타입은 income 또는 expense만 입력할 수 있습니다.")

        

        for transaction in self.repository.load_transactions():
            if start_date and transaction.date < start_date:
                continue

            if end_date and transaction.date > end_date:
                continue

            if category and transaction.category != category:
                continue

            if transaction_type and transaction.type != transaction_type:
                continue

            if keyword and keyword.lower() not in transaction.memo.lower():
                continue

            if tag and tag not in transaction.tags:
                continue

            yield transaction


class ExportService:
    def __init__(self, repository: FileRepository):
        self.repository = repository

    def export_transactions(
            self,
            output_path: str,
            month: str | None = None,
            start_date: str | None = None,
            end_date: str | None = None
    ) -> int:

        if month is None and (start_date is None or end_date is None):
            raise ValueError("월 또는 시작 날짜와 종료 날짜를 입력해야 합니다.")

        if month is not None and (start_date is not None or end_date is not None):
            raise ValueError("월별 내보내기와 기간별 내보내기는 구분해서 입력해야 합니다.")

        if month is not None:
            try:
                datetime.strptime(month, "%Y-%m")
            except ValueError:
                raise ValueError("월 형식이 올바르지 않습니다. (YYYY-MM)")

        
        
        count = 0

        with open(output_path, "w", encoding="utf-8") as file:
            writer = csv.writer(file)

            writer.writerow(
                [
                    "date",
                    "type",
                    "category",
                    "amount",
                    "memo",
                    "tags",
                    "crated_at"
                ]
            )

            for transaction in self.repository.load_transactions():
                if month and not transaction.date.startswith(month):
                    continue

                if start_date and transaction.date < start_date:
                    continue

                if end_date and transaction.date > end_date:
                    continue

                writer.writerow(
                    [
                        transaction.date,
                        transaction.type,
                        transaction.category,
                        transaction.amount,
                        transaction.memo,
                        ",".join(transaction.tags),
                        transaction.created_at
                    ]
                )

                count += 1

        return count


class ImportService:
    def __init__(self, transaction_service: TransactionService):
        self.transaction_service = transaction_service

    def import_transactions(self, input_path: str) -> tuple[int, int]:
        imported = 0
        skipped = 0
        new_transactions = []

        try:
            with open(input_path, "r", encoding="utf-8", newline="") as file:
                reader = csv.DictReader(file)

                required_colums = {
                    "date",
                    "type",
                    "category",
                    "amount"
                }

                if reader.fieldnames is None:
                    raise ValueError("CSV 파일에 헤더가 없습니다.")

                missing_columns = required_colums - set(reader.fieldnames)

                if missing_columns:
                    raise ValueError(
                        f"CSV필수 컬럼이 누락되었습니다.: {', '.join(sorted(missing_columns))}"
                    )


                for row in reader:
                    if None in row:
                        skipped += 1
                        continue

                    if any(not (row.get(column) or "").strip() for column in required_colums):
                        skipped += 1
                        continue

                    try:
                        amount = int(row["amount"])

                        memo = row.get("memo", "")
                        tags = [
                            tag.strip()
                            for tag in row.get("tags", "").split(",")
                            if tag.strip()
                        ]

                        self.transaction_service.validate_transaction(
                            row["date"],
                            row["type"],
                            amount,
                            row["category"],
                            memo,
                            tags
                        )

                        transaction = Transaction(
                            id=self.transaction_service.generate_transaction_id(),
                            type=row["type"],
                            date=row["date"],
                            amount=amount,
                            category=row["category"],
                            memo=row.get("memo", ""),
                            tags=[
                                tag.strip()
                                for tag in row.get("tags", "").split(",")
                                if tag.strip()
                            ],
                            created_at=row.get("created_at") or datetime.now().isoformat()
                        )

                        new_transactions.append(transaction)

                    except (ValueError, KeyError) as error:
                        skipped += 1
                        print(f"[가져오기 건너뜀] {reader.line_num}번째 행: {error}")

        except FileNotFoundError:
            raise ValueError(f"CSV 파일을 찾을 수 없습니다: {input_path}")

        except PermissionError:
            raise ValueError(f"CSV 파일을 읽을 권한이 없습니다: {input_path}")

        except UnicodeDecodeError:
            raise ValueError("CSV 파일의 인코딩이 UTF-8이 아닙니다.")

        if new_transactions:
            if self.transaction_service.add_transactions(new_transactions):
                imported = len(new_transactions)

            else:
                skipped += len(new_transactions)


        return imported, skipped