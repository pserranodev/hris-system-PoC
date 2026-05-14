from abc import ABC, abstractmethod
from typing import Optional
from persistence.port import PersistencePort

_GET_BY_ID = "SELECT * FROM employees WHERE id = :id"

_LIST_ACTIVE = """
    SELECT * FROM employees
    WHERE is_active = TRUE
    ORDER BY last_name, first_name
"""

_CREATE = """
    INSERT INTO employees (first_name, last_name, email, phone, position, department, hire_date)
    VALUES (:first_name, :last_name, :email, :phone, :position, :department, :hire_date)
    RETURNING *
"""

_UPDATE = """
    UPDATE employees
    SET first_name = :first_name, last_name  = :last_name, email      = :email,
        phone      = :phone,      position   = :position,  department = :department,
        updated_at = CURRENT_TIMESTAMP
    WHERE id = :id
"""

class EmployeeRepository(ABC):

    @abstractmethod
    async def get_by_id(self, employee_id: int) -> Optional[dict]: ...

    @abstractmethod
    async def list_active(self) -> list[dict]: ...

    @abstractmethod
    async def create(self, first_name: str, last_name: str, email: str,
                     phone: Optional[str], position: Optional[str],
                     department: Optional[str], hire_date: Optional[str]) -> dict: ...

    @abstractmethod
    async def update(self, employee_id: int, first_name: str, last_name: str,
                     email: str, phone: Optional[str], position: Optional[str],
                     department: Optional[str]) -> None: ...


class SQLEmployeeRepository(EmployeeRepository):

    def __init__(self, db: PersistencePort):
        self._db = db

    async def get_by_id(self, employee_id: int) -> Optional[dict]:
        return await self._db.fetch_one(_GET_BY_ID, {"id": employee_id})

    async def list_active(self) -> list[dict]:
        return await self._db.fetch_all(_LIST_ACTIVE)

    async def create(self, first_name: str, last_name: str, email: str,
                     phone: Optional[str] = None, position: Optional[str] = None,
                     department: Optional[str] = None, hire_date: Optional[str] = None) -> dict:
        return await self._db.fetch_one(_CREATE, {
            "first_name": first_name, "last_name": last_name, "email": email,
            "phone": phone, "position": position,
            "department": department, "hire_date": hire_date,
        })

    async def update(self, employee_id: int, first_name: str, last_name: str,
                     email: str, phone: Optional[str] = None,
                     position: Optional[str] = None, department: Optional[str] = None) -> None:
        await self._db.execute(_UPDATE, {
            "id": employee_id, "first_name": first_name, "last_name": last_name,
            "email": email, "phone": phone, "position": position, "department": department,
        })
