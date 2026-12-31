import sys
from budget_app.models import Transaction, Category
from budget_app.services import TransactionService, CategoryService, BudgetService, SummaryService, TransactionListService,TransactionSearchService, ExportService, ImportService
from budget_app.repository import FileRepository
from budget_app.cli import BudgetCLI

def main():
    try:
        cli = BudgetCLI()
        cli.run()
        return 0

    except (ValueError, OSError) as error:
        print(f"[오류] {error}")
        print("[힌트] 입력값이나 데이터 파일 경로를 확인해 주세요.")
        return 1

    except Exception as error:
        print(f"[예상하지 못한 오류] {error}")
        print("[힌트] 오류 내용을 확인하고 프로그램 코드를 점검해 주세요.")
        return 1

    except BaseException as error:
        return 1


if __name__=="__main__":
    sys.exit(main())