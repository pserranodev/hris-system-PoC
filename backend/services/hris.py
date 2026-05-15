from datetime import date, timedelta
from typing import Optional
from fastapi import HTTPException

from persistence.repositories.employee import EmployeeRepository
from persistence.repositories.contract import ContractRepository
from persistence.repositories.vacation import VacationRepository
from persistence.repositories.emergency_contact import EmergencyContactRepository


class HRISService:
    # Typed against the ABCs — any compliant implementation can be injected

    def __init__(self, employees: EmployeeRepository,
                 contracts: ContractRepository,
                 vacations: VacationRepository,
                 emergency_contacts: EmergencyContactRepository):
        self._employees = employees
        self._contracts = contracts
        self._vacations = vacations
        self._emergency_contacts = emergency_contacts

    # ------------------------------------------------------------------
    # Employees
    # ------------------------------------------------------------------

    async def get_employee(self, employee_id: int) -> dict:
        employee = await self._employees.get_by_id(employee_id)
        if not employee:
            raise HTTPException(status_code=404, detail="Employee not found")
        return employee

    async def list_active_employees(self) -> list[dict]:
        return await self._employees.list_active()

    async def create_employee(self, first_name: str, last_name: str, email: str,
                              phone: Optional[str] = None, position: Optional[str] = None,
                              department: Optional[str] = None,
                              hire_date: Optional[str] = None) -> dict:
        return await self._employees.create(
            first_name=first_name, last_name=last_name, email=email,
            phone=phone, position=position, department=department, hire_date=hire_date,
        )

    async def update_employee(self, employee_id: int, first_name: str, last_name: str,
                              email: str, phone: Optional[str] = None,
                              position: Optional[str] = None,
                              department: Optional[str] = None) -> dict:
        await self.get_employee(employee_id)
        await self._employees.update(
            employee_id=employee_id, first_name=first_name, last_name=last_name,
            email=email, phone=phone, position=position, department=department,
        )
        return await self.get_employee(employee_id)

    async def deactivate_employee(self, employee_id: int) -> None:
        await self.get_employee(employee_id)
        await self._employees.deactivate(employee_id)

    # ------------------------------------------------------------------
    # Contracts
    # ------------------------------------------------------------------

    async def list_employee_contracts(self, employee_id: int) -> list[dict]:
        await self.get_employee(employee_id)
        return await self._contracts.list_by_employee(employee_id)

    async def get_active_contract(self, employee_id: int) -> Optional[dict]:
        return await self._contracts.get_active_by_employee(employee_id)

    async def create_contract(self, employee_id: int, title: str, start_date: str,
                              salary: str, vacation_days_per_year: int,
                              notice_period_days: int,
                              end_date: Optional[str] = None,
                              changed_by: Optional[int] = None) -> dict:
        await self.get_employee(employee_id)

        previous = await self._contracts.get_active_by_employee(employee_id)
        if previous:
            await self._contracts.deactivate(previous["id"])
            await self._contracts.make_change(
                employee_id=employee_id,
                prev_position=previous.get("title"),
                prev_salary=str(previous.get("salary")),
                current_position=title,
                current_salary=salary,
                changed_by=changed_by,
            )

        return await self._contracts.create(
            employee_id=employee_id, title=title, start_date=start_date,
            end_date=end_date, salary=salary,
            vacation_days_per_year=vacation_days_per_year,
            notice_period_days=notice_period_days,
        )

    async def list_expiring_contracts(self, within_days: int = 30) -> list[dict]:
        today = date.today()
        cutoff = date.today() + timedelta(days=within_days)
        return await self._contracts.list_expiring_soon(today=today, cutoff=cutoff)

    # ------------------------------------------------------------------
    # Vacations
    # ------------------------------------------------------------------

    async def get_vacation_balance(self, employee_id: int,
                                   year: Optional[int] = None) -> dict:
        year = year or date.today().year
        contract = await self._contracts.get_active_by_employee(employee_id)
        if not contract:
            raise HTTPException(status_code=404, detail="No active contract for this employee")

        days_total = contract["vacation_days_per_year"]
        days_used = await self._vacations.get_days_used(employee_id, year)
        return {
            "year": year,
            "total": days_total,
            "used": days_used,
            "available": days_total - days_used,
        }

    async def request_vacation(self, employee_id: int, start_date: str,
                               end_date: str, notes: Optional[str] = None) -> dict:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
        if end < start:
            raise HTTPException(status_code=400, detail="end_date must be after start_date")

        days_requested = (end - start).days + 1
        balance = await self.get_vacation_balance(employee_id)
        if days_requested > balance["available"]:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient vacation days: {days_requested} requested, {balance['available']} available",
            )

        return await self._vacations.create(
            employee_id=employee_id, start_date=start, end_date=end,
            days_requested=days_requested, notes=notes,
        )

    async def list_vacation_requests(self, employee_id: int) -> list[dict]:
        await self.get_employee(employee_id)
        return await self._vacations.list_by_employee(employee_id)

    async def resolve_vacation(self, request_id: int, status: str,
                               resolver_user_id: int) -> None:
        if status not in ("approved", "rejected"):
            raise HTTPException(status_code=400, detail="status must be 'approved' or 'rejected'")
        await self._vacations.resolve(request_id, status, resolver_user_id)

    # ------------------------------------------------------------------
    # Emergency contacts
    # ------------------------------------------------------------------

    async def list_emergency_contacts(self, employee_id: int) -> list[dict]:
        await self.get_employee(employee_id)
        return await self._emergency_contacts.list_by_employee(employee_id)
