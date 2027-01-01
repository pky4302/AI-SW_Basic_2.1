import argparse
from budget_app.repository import FileRepository
from budget_app.services import (
    TransactionService,
    CategoryService,
    BudgetService,
    SummaryService,
    TransactionListService,
    TransactionSearchService,
    ImportService,
    ExportService,
)
from budget_app.decorators import log_execution


class BudgetCLI:

    def __init__(self):
        self.parser = argparse.ArgumentParser(add_help=False)
        # self.parser.add_argument(
        #     "-help",
        #     action="help",
        #     help="사용 방법 출력"
        # )

        self.parser.add_argument(
            "-data-dir",
            default="data",
            help="데이터 저장 폴더 경로 (기본값: data)"
        )

        self.subparsers = self.parser.add_subparsers(dest="command", required=True)
                                                    #사용자가 입력한 명령어를 command 속성에 저장
        
        add_paser = self.subparsers.add_parser("add", add_help=False)
        self.add_help_argument(add_paser)

        list_parser = self.subparsers.add_parser("list")
        self.add_help_argument(list_parser)
        list_parser.add_argument(
            "-limit",
            type=int,
            default=10,
            help="조회할 거래 개수"
        )

        

        search_parser = self.subparsers.add_parser("search", add_help=False)
        self.add_help_argument(search_parser)
        search_parser.add_argument("-from", dest="start_date", help="범위시작날짜")
        search_parser.add_argument("-to", dest="end_date", help="범위끝날짜")
        search_parser.add_argument("-category")
        search_parser.add_argument("-type", choices=["income", "expense"], help="둘 중 하나로 검색")
        search_parser.add_argument("-q", dest="keyword")
        search_parser.add_argument("-tag")

        summary_parser = self.subparsers.add_parser("summary", add_help=False)
        self.add_help_argument(summary_parser)
        summary_parser.add_argument(
            "-month",
            required=True,
            help="요약할 월 (YYYY-MM)"
        )
        
        summary_parser.add_argument(
            "-top",
            type=int,
            default=3,
            help="출력할 지출 카테고리 개수"
        )




        budget_parser = self.subparsers.add_parser("budget", add_help=False)
        self.add_help_argument(budget_parser)
        budget_subparsers = budget_parser.add_subparsers(
            dest="budget_command",
            required=True
        )

        set_parser = budget_subparsers.add_parser("set", add_help=False)
        self.add_help_argument(set_parser)

        set_parser.add_argument(
            "-month",
            required=True,
            help="예산을 설정할 월 (YYYY-MM)"
        )

        set_parser.add_argument(
            "-amount",
            type=int,
            required=True,
            help="월 예산 금액"
        )

        category_parser = self.subparsers.add_parser("category", add_help=False)
        self.add_help_argument(category_parser)
        category_subparsers = category_parser.add_subparsers(
            dest="category_command",
            required=True
        )

        category_add_parser = category_subparsers.add_parser("add", add_help=False)
        self.add_help_argument(category_add_parser)
        category_list_parser = category_subparsers.add_parser("list", add_help=False)
        self.add_help_argument(category_list_parser)
        category_remove_parser = category_subparsers.add_parser("remove", add_help=False)
        self.add_help_argument(category_remove_parser)


        
        update_parser = self.subparsers.add_parser("update", add_help=False)
        self.add_help_argument(update_parser)
        update_parser.add_argument(
            "-id",
            required=True,
            help="수정할 거래 ID"
        )

        delete_parser = self.subparsers.add_parser("delete", add_help=False)
        self.add_help_argument(delete_parser)
        delete_parser.add_argument(
            "-id",
            required=True,
            help="삭제할 거래 ID"
        )

        import_parser = self.subparsers.add_parser("import", add_help=False)
        self.add_help_argument(import_parser)
        import_parser.add_argument(
            "-from",
            dest="input_path",
            required=True,
            help="가져올 CSV 파일 경로"
        )

        export_parser = self.subparsers.add_parser("export", add_help=False)
        self.add_help_argument(export_parser)
        export_parser.add_argument(
            "-out",
            required=True,
            help="내보낼 CSV 파일 경로"
        )

        export_parser.add_argument(
            "-month",
            help="내보낼 월 (YYYY-MM)"
        )

        export_parser.add_argument(
            "-from",
            dest="start_date",
            help="시작 날짜 (YYYY-MM-DD)"
        )

        export_parser.add_argument(
            "-to",
            dest="end_date",
            help="종료 날짜 (YYYY-MM-DD)"
        )

        self.args = self.parse_args()

        repository = FileRepository(data_dir=self.args.data_dir)
        
        self.transaction_service = TransactionService(repository)
        self.category_service = CategoryService(repository)
        self.budget_service = BudgetService(repository)
        self.summary_service = SummaryService(repository)
        self.transaction_list_service = TransactionListService(repository)
        self.transaction_search_service = TransactionSearchService(repository)
        
        self.import_service = ImportService(self.transaction_service)
        self.export_service = ExportService(repository)

        


    #명령어 등록
    def parse_args(self) -> argparse.Namespace:
        return self.parser.parse_args()

    #도움말 옵션 추가 공통 함수
    def add_help_argument(self, parser):
        parser.add_argument(
            "-help",
            action="help",
            help="사용 방법 출력"
        )

    #CLI 실행
    def run(self):
        args = self.args
        if args.command == "add":
            self.add_transaction()

        elif args.command == "category":
            if args.category_command == "list":
                self.list_categories()
            elif args.category_command == "add":
                self.add_category()
            elif args.category_command == "remove":
                self.remove_category()

        elif args.command == "list":
            self.list_transactions(args.limit)

        elif args.command == "search":
            self.search_transactions(args)

        elif args.command == "summary":
            self.show_summary(month=args.month, top_n=args.top)

        elif args.command == "budget":
            if args.budget_command == "set":
                self.set_budget(month=args.month, amount=args.amount)

        elif args.command == "delete":
            self.delete_transaction(transaction_id=args.id)

        elif args.command == "update":
            self.update_transaction(transaction_id=args.id)

        elif args.command == "import":
            self.import_transactions(input_path=args.input_path)

        elif args.command == "export":
            self.export_transactions(
                output_path=args.out,
                month=args.month,
                start_date=args.start_date,
                end_date=args.end_date
            )



    #거래추가
    @log_execution
    def add_transaction(self):
        

        date = input("날짜(YYYY-MM-DD): ")
        transaction_type = input("타입(income/expense): ")

        self.list_categories()
        category = input("카테고리: ")

        try:
            amount = int(input("금액(양수): "))
        except ValueError:
            print("[오류] 금액은 정수로 입력해야 합니다.")
            return
        memo = input("메모(선택): ")

        tags_input = input("태그(쉼표로 구분, 없으면 엔터): ")
        tags = [
            tag.strip()
            for tag in tags_input.split(",")
            if tag.strip()
        ]

        try:
            transaction = self.transaction_service.add_transaction(
                date=date,
                transaction_type=transaction_type,
                amount=amount,
                category_name=category,
                memo=memo,
                tags=tags
            )

        except ValueError as error:
            print(f"[오류] {error}")
            return

        if transaction:
            print(f"[저장 완료] id={transaction.id}")
        else:
            print("[저장 실패] 거래를 저장하지 못했습니다.")

    #거래조회(범위)
    def list_transactions(self, limit: int):
        transactions = self.transaction_list_service.get_transactions(limit)

        print("\n[거래 목록]")

        try:
            for transaction in transactions:
                print(
                    f"{transaction.id} | "
                    f"{transaction.date} | "
                    f"{transaction.type} | "
                    f"{transaction.category} | "
                    f"{transaction.amount} | "
                    f"{transaction.memo} | "
                    f"{', '.join(transaction.tags)} | "
                )

        except ValueError as error:
            print(f"[오류] {error}")

    #검색결과조회
    def search_transactions(self, args):
        transactions = self.transaction_search_service.search_transactions(
            start_date=args.start_date,
            end_date=args.end_date,
            category=args.category,
            transaction_type=args.type,
            keyword=args.keyword,
            tag=args.tag
        )

        print("\n[검색 결과]")

        found = False

        try:
            for transaction in transactions:
                found = True

                print(
                    f"{transaction.id} | "
                    f"{transaction.date} | "
                    f"{transaction.type} | "
                    f"{transaction.category} | "
                    f"{transaction.amount} | "
                    f"{transaction.memo} | "
                    f"{', '.join(transaction.tags)}"
                )

        except ValueError as error:
            print(f"[오류] {error}")
            return

        if not found:
            print("검색 결과가 없습니다.")

    #거래수정
    def update_transaction(self, transaction_id: str):
        transaction = self.transaction_service.get_transaction(transaction_id)

        if transaction is None:
            print("[수정 실패] 해당 거래를 찾을 수 없습니다.")
            return

        print("\n[현재 거래 정보]")
        print(f"날짜: {transaction.date}")
        print(f"타입: {transaction.type}")
        print(f"카테고리: {transaction.category}")
        print(f"금액: {transaction.amount}")
        print(f"메모: {transaction.memo}")
        print(f"태그: {', '.join(transaction.tags)}")

        date_input = input(f"날짜({transaction.date}): ")
        date = date_input if date_input else transaction.date

        type_input = input(f"타입(income/expense)({transaction.type}): ")
        transaction_type = type_input if type_input else transaction.type

        self.list_categories()
        category_input = input(f"카테고리({transaction.category}): ")
        category = category_input if category_input else transaction.category

        amount_input = input(f"금액({transaction.amount}): ")

        if amount_input:
            try:
                amount = int(amount_input)
            except ValueError:
                print("[오류] 금액은 정수로 입력해야 합니다.")
                return
        else:
            amount = transaction.amount

        memo_input = input(f"메모({transaction.memo}): ")
        memo = memo_input if memo_input else transaction.memo

        tags_input = input(
            f"태그({', '.join(transaction.tags)}): "
        )

        if tags_input:
            tags = [
                tag.strip()
                for tag in tags_input.split(",")
                if tag.strip()
            ]
        else:
            tags = transaction.tags

        
        try:
            updated_transaction = self.transaction_service.update_transaction(
                transaction_id=transaction_id,
                date=date,
                transaction_type=transaction_type,
                amount=amount,
                category_name=category,
                memo=memo,
                tags=tags
            )

        except ValueError as error:
            print(f"[오류] {error}")
            return

        if updated_transaction:
            print(f"[수정 완료] id={updated_transaction.id}")
        else:
            print("[수정 실패] 거래를 저장하지 못했습니다.")


    #거래삭제
    def delete_transaction(self, transaction_id: str):
        result = self.transaction_service.delete_transaction(transaction_id)

        if result:
            print(f"[삭제 완료] id={transaction_id}")
        else:
            print(f"[삭제 실패] 해당 거래를 찾을 수 없습니다. id={transaction_id}")

    #카테고리조회
    def list_categories(self):
        categories = self.category_service.list_categories()

        print("\n[카테고리 목록]")

        for category in categories:
            print(f"- {category.name}")


    #카테고리추가
    def add_category(self):
        name = input("카테고리명: ")

        try:
            result = self.category_service.add_category(name)
        except ValueError as error:
            print(f"[오류] {error}")
            return

        if result:
            print(f"[저장 완료] category={name}")
        else:
            print("[저장 실패] 이미 존재하는 카테고리입니다.")

    #카테고리삭제
    def remove_category(self):
        self.list_categories()
        name = input("삭제할 카테고리명: ")

        try:
            result = self.category_service.remove_category(name)
        except ValueError as error:
            print(f"[오류] {error}")
            return

        if result:
            print(f"[삭제 완료] category={name}")
        else:
            print("[삭제 실패] 존재하지 않는 카테고리입니다.")

   


    #월별요약출력
    def show_summary(self, month: str, top_n: int):
        try:
            summary = self.summary_service.get_summary(month, top_n)
        except ValueError as error:
            print(f"[오류] {error}")
            return

        print(f"\n[{summary['month']} 월별 요약]")

        if not summary["has_data"]:
            print("데이터가 없습니다.")
            return

        print(f"총 수입: {summary['income']:,}원")
        print(f"총 지출: {summary['expense']:,}원")
        print(f"잔액: {summary['balance']:,}원")

        if summary["budget_amount"] is not None:
            print(f"예산: {summary['budget_amount']:,}원")
            print(f"예산 사용률: {summary['budget_usage_rate']:.1f}%")

            if summary["budget_exceeded"]:
                print("[경고] 월 예산을 초과했습니다.")

        print(f"\n[지출 TOP {top_n}]")

        if summary["top_categories"]:
            for rank, (category, amount) in enumerate(
                summary["top_categories"],
                start=1
            ):
                print(f"{rank}. {category}: {amount:,}원")
        else:
            print("지출 내역이 없습니다.")

    #예산설정
    def set_budget(self, month: str, amount: int):
        try:
            result = self.budget_service.set_budget(
                month=month,
                amount=amount
            )
        except ValueError as error:
            print(f"[오류] {error}")
            print("[힌트] 월은 YYYY-MM 형식, 금액은 양의 정수로 입력하세요.")
            return

        if result:
            print(f"[저장 완료] {month} 예산 {amount:,}원")
        else:
            print("[오류] 예산 설정에 실패했습니다.")



    #CSV 가져오기
    def import_transactions(self, input_path: str):
        try:
            imported, skipped = self.import_service.import_transactions(input_path)

        except ValueError as error:
            print(f"[오류] {error}")
            print("[힌트] CSV 파일 경로, 인코딩, 필수 컬럼을 확인하세요.")
            return

        except OSError as error:
            print(f"[파일 오류] CSV 파일을 읽지 못했습니다: {error}")
            return

        print(f"[가져오기 완료] 성공: {imported}건")
        print(f"[가져오기 건너뜀] {skipped}건")

    #CSV 내보내기
    def export_transactions(
            self,
            output_path: str,
            month: str | None = None,
            start_date: str | None = None,
            end_date: str | None = None,
    ):
        try:
            exported = self.export_service.export_transactions(
                output_path=output_path,
                month=month,
                start_date=start_date,
                end_date=end_date
            )
        except ValueError as error:
            print(f"[오류] {error}")
            return
        except OSError as error:
            print(f"[파일 오류] CSV 파일을 저장하지 못했습니다: {error}")
            print("[힌트] 파일 경로와 쓰기 권한을 확인하세요.")
            return

        print(f"[내보내기 완료] {output_path} ({exported}건)")

        