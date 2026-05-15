from abc import ABC, abstractmethod
from persistence.port import PersistencePort

_LIST_BY_EMPLOYEE = """
    SELECT * FROM emergency_contacts
    WHERE employee_id = :employee_id
    ORDER BY id
"""


class EmergencyContactRepository(ABC):

    @abstractmethod
    async def list_by_employee(self, employee_id: int) -> list[dict]: ...


class SQLEmergencyContactRepository(EmergencyContactRepository):

    def __init__(self, db: PersistencePort):
        self._db = db

    async def list_by_employee(self, employee_id: int) -> list[dict]:
        return await self._db.fetch_all(_LIST_BY_EMPLOYEE, {"employee_id": employee_id})
