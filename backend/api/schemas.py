from pydantic import BaseModel
from typing import Optional


class EmployeeCreate(BaseModel):
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None
    position: Optional[str] = None
    department: Optional[str] = None
    hire_date: Optional[str] = None


class EmployeeUpdate(BaseModel):
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None
    position: Optional[str] = None
    department: Optional[str] = None


class ContractCreate(BaseModel):
    title: str
    start_date: str
    end_date: Optional[str] = None
    salary: str
    vacation_days_per_year: int = 25
    notice_period_days: int = 30


class VacationRequestCreate(BaseModel):
    start_date: str
    end_date: str
    notes: Optional[str] = None


class VacationResolve(BaseModel):
    status: str
    resolver_user_id: int


class LoginRequest(BaseModel):
    email: str
    password: str
