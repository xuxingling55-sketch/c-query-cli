from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, TimeoutError
from dataclasses import dataclass, field
from typing import Protocol


class QueryTimeout(RuntimeError):
    pass


@dataclass(frozen=True)
class QueryResult:
    columns: list[str]
    rows: list[dict[str, object]]
    engine: str
    notices: list[str] = field(default_factory=list)


class Engine(Protocol):
    name: str

    def execute(self, sql: str) -> QueryResult:
        ...


def execute_with_timeout(engine: Engine, sql: str, timeout_seconds: int) -> QueryResult:
    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(engine.execute, sql)
        try:
            return future.result(timeout=timeout_seconds)
        except TimeoutError as exc:
            raise QueryTimeout(
                f"{engine.name} 查询超过 {timeout_seconds} 秒，准备切换引擎"
            ) from exc
