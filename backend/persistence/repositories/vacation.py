from abc import ABC, abstractmethod
from typing import Optional
from persistence.port import PersistencePort

_LIST_BY_EMPLOYEE = """
    SELECT * FROM vacation_requests
    WHERE employee_id = :employee_id
    ORDER BY requested_at DESC
"""

_DAYS_USED = """
    SELECT COALESCE(SUM(days_requested), 0) AS total
    FROM vacation_requests
    WHERE employee_id = :employee_id
      AND status = 'approved'
      AND start_date >= :year_start
      AND start_date < :year_end
"""

_CREATE = """
    INSERT INTO vacation_requests (employee_id, start_date, end_date, days_requested, notes)
    VALUES (:employee_id, :start_date, :end_date, :days_requested, :notes)
    RETURNING *
"""

_RESOLVE = """
    UPDATE vacation_requests
    SET status = :status,
        resolved_at = CURRENT_TIMESTAMP,
        resolver_user_id = :resolver_user_id
    WHERE id = :id
"""


class VacationRepository(ABC):

    @abstractmethod
    async def list_by_employee(self, employee_id: int) -> list[dict]: ...

    @abstractmethod
    async def get_days_used(self, employee_id: int, year: int) -> int: ...

    @abstractmethod
    async def create(self, employee_id: int, start_date: str, end_date: str,
                     days_requested: int, notes: Optional[str]) -> dict: ...

    @abstractmethod
    async def resolve(self, request_id: int, status: str, resolver_user_id: int) -> None: ...


class SQLVacationRepository(VacationRepository):

    def __init__(self, db: PersistencePort):
        self._db = db

    async def list_by_employee(self, employee_id: int) -> list[dict]:
        return await self._db.fetch_all(_LIST_BY_EMPLOYEE, {"employee_id": employee_id})

    async def get_days_used(self, employee_id: int, year: int) -> int:
        row = await self._db.fetch_one(_DAYS_USED, {
            "employee_id": employee_id,
            "year_start": f"{year}-01-01",
            "year_end": f"{year + 1}-01-01",
        })
        return int(row["total"]) if row else 0

    async def create(self, employee_id: int, start_date: str, end_date: str,
                     days_requested: int, notes: Optional[str] = None) -> dict:
        return await self._db.fetch_one(_CREATE, {
            "employee_id": employee_id, "start_date": start_date,
            "end_date": end_date, "days_requested": days_requested, "notes": notes,
        })

    async def resolve(self, request_id: int, status: str, resolver_user_id: int) -> None:
        await self._db.execute(_RESOLVE, {
            "id": request_id, "status": status, "resolver_user_id": resolver_user_id,
        })
