from fastapi import APIRouter, Depends
from api.deps import get_service
from api.schemas import (
    EmployeeCreate, EmployeeUpdate,
    ContractCreate,
    VacationRequestCreate, VacationResolve,
)
from services.hris import HRISService

router = APIRouter()


# ----------------------------------------------------------------------
# Dashboard
# ----------------------------------------------------------------------

@router.get("/dashboard")
async def dashboard(within_days: int = 30, svc: HRISService = Depends(get_service)):
    employees = await svc.list_active_employees()
    expiring = await svc.list_expiring_contracts(within_days=within_days)
    return {"active_employees": employees, "expiring_contracts": expiring}


# ----------------------------------------------------------------------
# Employees
# ----------------------------------------------------------------------

@router.get("/employees")
async def list_employees(svc: HRISService = Depends(get_service)):
    return await svc.list_active_employees()


@router.get("/employees/{employee_id}")
async def get_employee(employee_id: int, svc: HRISService = Depends(get_service)):
    return await svc.get_employee(employee_id)


@router.post("/employees", status_code=201)
async def create_employee(body: EmployeeCreate, svc: HRISService = Depends(get_service)):
    return await svc.create_employee(**body.model_dump())


@router.put("/employees/{employee_id}")
async def update_employee(employee_id: int, body: EmployeeUpdate,
                          svc: HRISService = Depends(get_service)):
    return await svc.update_employee(employee_id=employee_id, **body.model_dump())


@router.delete("/employees/{employee_id}", status_code=204)
async def deactivate_employee(employee_id: int, svc: HRISService = Depends(get_service)):
    await svc.deactivate_employee(employee_id)


# ----------------------------------------------------------------------
# Contracts
# ----------------------------------------------------------------------

@router.get("/employees/{employee_id}/contracts")
async def list_contracts(employee_id: int, svc: HRISService = Depends(get_service)):
    return await svc.list_employee_contracts(employee_id)


@router.post("/employees/{employee_id}/contracts", status_code=201)
async def create_contract(employee_id: int, body: ContractCreate,
                          svc: HRISService = Depends(get_service)):
    return await svc.create_contract(employee_id=employee_id, **body.model_dump())


@router.get("/contracts/expiring")
async def expiring_contracts(within_days: int = 30, svc: HRISService = Depends(get_service)):
    return await svc.list_expiring_contracts(within_days=within_days)


@router.delete("/contracts/{contract_id}", status_code=204)
async def deactivate_contract(contract_id: int, svc: HRISService = Depends(get_service)):
    await svc._contracts.deactivate(contract_id)


# ----------------------------------------------------------------------
# Vacations
# ----------------------------------------------------------------------

@router.get("/employees/{employee_id}/vacations")
async def list_vacations(employee_id: int, svc: HRISService = Depends(get_service)):
    return await svc.list_vacation_requests(employee_id)


@router.get("/employees/{employee_id}/vacations/balance")
async def vacation_balance(employee_id: int, year: int | None = None,
                           svc: HRISService = Depends(get_service)):
    return await svc.get_vacation_balance(employee_id, year=year)


@router.post("/employees/{employee_id}/vacations", status_code=201)
async def request_vacation(employee_id: int, body: VacationRequestCreate,
                           svc: HRISService = Depends(get_service)):
    return await svc.request_vacation(employee_id=employee_id, **body.model_dump())


@router.patch("/vacations/{request_id}/resolve", status_code=204)
async def resolve_vacation(request_id: int, body: VacationResolve,
                           svc: HRISService = Depends(get_service)):
    await svc.resolve_vacation(request_id=request_id, **body.model_dump())
