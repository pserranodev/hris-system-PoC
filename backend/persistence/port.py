from abc import ABC, abstractmethod
from typing import Any, Optional


class PersistencePort(ABC):

    @abstractmethod
    async def execute(self, query: str, params: Optional[dict] = None) -> int:
        """Run an INSERT / UPDATE / DELETE. Returns rows affected."""
        ...

    @abstractmethod
    async def fetch_one(self, query: str, params: Optional[dict] = None) -> Optional[dict]:
        """Run a SELECT expected to return at most one row. Returns None if no match."""
        ...

    @abstractmethod
    async def fetch_all(self, query: str, params: Optional[dict] = None) -> list[dict]:
        """Run a SELECT returning multiple rows."""
        ...

