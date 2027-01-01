# AI-SW_Basic_2.1
나만의 용돈 기입장 프로그램 만들기

```
1.프로그램 개념

  거래 데이터를 입력 저장 후 수정 삭제 할 수 있다. 저장소에서 거래 데이터를 읽어 CSV 형식으로 전환(export)할 수 있고, 
  CSV 형식을 읽어 JSON으로 저장(import) 할 수 있다.

  거래 데이터 입력은 과거 데이터 입력을 받지 않고, 현 시점 기준 데이터만 입력할 수 있다는 조건 하에서 프로그램을 구현.

  이유는 과거 데이터가 입력된다면 과거 데이터에 대한 정확한 시간 정보를 구하기 어렵기에, 만약 같은 과거 날짜가

  존재한다면 시간 기준으로 이들 간에 정확한 정렬이 불가능하기 때문이다.

```
```
2. 프로그램 구조 [책임분리]

   2-1. CLI (화면)

          Class BudgetCLI

        함수 매개변수 값을 입력 후 등록된 함수를 실행하고 service에 있는 함수를 호출하기 위한 화면.

   2-2. service (검사)

          Class TransactionService
          Class CategoryService
          Class BudgetService
          Class SummaryService
          Class TransactionListService
          Class TransactionSearchService
          Class ImportService
          Class ExportService

        CLI에서 받아온 매개변수를 검증(예외처리)하고 저장소(repository)에 등록된 함수를 호출함.

   2-3. repository (저장소)

          Class FileRepository

        호출을 받으면 내부 저장 함수가 데이터를 저장함, 반환값은 필요 시 호출부에 넘겨줌.
```
```
3. 클래스와 의존성 주입

   CLI, service, repository 모두 클래스를 통해 만들어지는 하나의 객체.

           CLI => 화면에서 입력받은 값을 받고 등록된 함수와 serivce 객체함수를 호출할 수 있는 객체.

           service => 입력받은 값을 예외처리하고 repository에 저장함수를 호출할 수 있는 객체.

           repository => service 객체가 호출하면 값을 저장할 수 있는 객체

    
    service 객체는 repository 객체에 저장함수를 호출할 수 있는 구조. service객체 내부에서 repository 객체 함수를 불러오기 위해
    service 객체를 생성자로 값을 넣을 때 repository 객체를 넣어주면, ex> self(service객체).repository.save() 식으로 repository 객체가
    가지고 있는 함수를 가져와 쓸 수 있다. 해당 방법을 통해 service가 repository 저장함수를 호출할 수 있게 되는 것.
    위 처리를 "의존성 주입" 이라 한다.

```
```
4. 프로그램 실행

   main()에서 실행을 시작. main()에서 BudgetCLI 객체 생성부터 시작한다. BudgetCLI 객체는 생성 시 service 객체에 repository를 주입한다
   그리고 주입된 service를 다시 BudgetCLI 객체가 활용할 수 있도록 의존성 주입한다.
   그러므로 BudgetCLI 객체가 main에서 실행되면 BudgetCLI 객체는 repository에 접근 가능한 service 객체를 활용할 수 있게 된다.

   main() 에서 BudgetCLI 객체 생성 후 객체 내부에 정의한 argparse에 등록된 명령어를 읽고 BudgetCLI 내부에 정의한 함수를 호출할 수 있게 된다.

   이후 정의된 함수 내부에 의존된 service객체함수를 호출, 호출받은 service객체 함수에서 예외처리 후 의존된 repository에 저장함수를 호출함.
    
```
```


```
   
