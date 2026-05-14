from abc import ABC, abstractmethod
from typing import Optional
from persistence.port import PersistencePort

_GET_BY_ID = "SELECT * FROM contracts WHERE id = :id"

_GET_ACTIVE_BY_EMPLOYEE = """
    SELECT * FROM contracts
    WHERE employee_id = :employee_id AND is_active = TRUE
    LIMIT 1
"""

_LIST_BY_EMPLOYEE = """
    SELECT * FROM contracts
    WHERE employee_id = :employee_id
    ORDER BY start_date DESC
"""

_LIST_EXPIRING_SOON = """
    SELECT c.*, e.first_name, e.last_name, e.email AS employee_email
    FROM contracts c
    JOIN employees e ON e.id = c.employee_id
    WHERE c.is_active = TRUE
      AND c.end_date IS NOT NULL
      AND c.end_date >= :today
      AND c.end_date <= :cutoff
    ORDER BY c.end_date
"""

_CREATE = """
    INSERT INTO contracts
        (employee_id, title, start_date, end_date, salary, vacation_days_per_year, notice_period_days)
    VALUES
        (:employee_id, :title, :start_date, :end_date, :salary, :vacation_days_per_year, :notice_period_days)
    RETURNING *
"""

_MAKE_CHANGE = """
    INSERT INTO contract_history
        (employee_id, prev_position, prev_salary, current_position, current_salary, changed_by)
    VALUES
        (:employee_id, :prev_position, :prev_salary, :current_position, :current_salary, :changed_by)
"""


class ContractRepository(ABC):

    @abstractmethod
    async def get_by_id(self, contract_id: int) -> Optional[dict]: ...

    @abstractmethod
    async def get_active_by_employee(self, employee_id: int) -> Optional[dict]: ...

    @abstractmethod
    async def list_by_employee(self, employee_id: int) -> list[dict]: ...

    @abstractmethod
    async def list_expiring_soon(self, today: str, cutoff: str) -> list[dict]: ...

    @abstractmethod
    async def create(self, employee_id: int, title: str, start_date: str,
                     salary: str, vacation_days_per_year: int, notice_period_days: int,
                     end_date: Optional[str]) -> dict: ...

    @abstractmethod
    async def make_change(self, employee_id: int, prev_position: Optional[str],
                         prev_salary: Optional[str], current_position: Optional[str],
                         current_salary: Optional[str], changed_by: Optional[int]) -> None: ...


class SQLContractRepository(ContractRepository):

    def __init__(self, db: PersistencePort):
        self._db = db

    async def get_by_id(self, contract_id: int) -> Optional[dict]:
        return await self._db.fetch_one(_GET_BY_ID, {"id": contract_id})

    async def get_active_by_employee(self, employee_id: int) -> Optional[dict]:
        return await self._db.fetch_one(_GET_ACTIVE_BY_EMPLOYEE, {"employee_id": employee_id})

    async def list_by_employee(self, employee_id: int) -> list[dict]:
        return await self._db.fetch_all(_LIST_BY_EMPLOYEE, {"employee_id": employee_id})

    async def list_expiring_soon(self, today: str, cutoff: str) -> list[dict]:
        return await self._db.fetch_all(_LIST_EXPIRING_SOON, {"today": today, "cutoff": cutoff})

    async def create(self, employee_id: int, title: str, start_date: str,
                     salary: str, vacation_days_per_year: int, notice_period_days: int,
                     end_date: Optional[str] = None) -> dict:
        return await self._db.fetch_one(_CREATE, {
            "employee_id": employee_id, "title": title,
            "start_date": start_date, "end_date": end_date,
            "salary": salary, "vacation_days_per_year": vacation_days_per_year,
            "notice_period_days": notice_period_days,
        })

    async def make_change(self, employee_id: int, prev_position: Optional[str],
                         prev_salary: Optional[str], current_position: Optional[str],
                         current_salary: Optional[str], changed_by: Optional[int]) -> None:
        await self._db.execute(_MAKE_CHANGE, {
            "employee_id": employee_id,
            "prev_position": prev_position, "prev_salary": prev_salary,
            "current_position": current_position, "current_salary": current_salary,
            "changed_by": changed_by,
        })
