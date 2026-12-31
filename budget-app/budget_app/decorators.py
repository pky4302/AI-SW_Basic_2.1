from functools import wraps
from typing import Callable, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")

def log_execution(func: Callable[P, R]) -> Callable[P, R]:
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print(f"[LOG] {func.__name__} 함수 실행")

        try:
            return func(*args, **kwargs)

        finally:
            print(f"[LOG] {func.__name__} 함수 종료")

    return wrapper