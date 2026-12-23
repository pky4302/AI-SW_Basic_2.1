from dataclasses import dataclass, field


#거래
@dataclass
class Transaction:
    id: str
    type: str
    date: str
    amount: int
    category: str
    memo: str = ""
    tags: list[str] = field(default_factory=list)

#카테고리
@dataclass
class Category:
    name: str


#월별예산
@dataclass
class Budget:
    month: str
    amount: int