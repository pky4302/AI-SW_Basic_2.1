from budget_app.models import Transaction, Category
from budget_app.repository import FileRepository

def main():
    repository = FileRepository()

    categories = repository.load_category()

    for category in categories:
        print(category)
    
if __name__=="__main__":
    main()
    