import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from persistence.adapters.postgresql.adapter import PostgreSQLAdapter
from persistence.repositories.employee import SQLEmployeeRepository
from persistence.repositories.contract import SQLContractRepository
from persistence.repositories.vacation import SQLVacationRepository
from services.hris import HRISService
import api.deps as deps
from api.routes import router

load_dotenv()

DATABASE_URL = (
    f"postgresql+asyncpg://"
    f"{os.environ['DB_USER']}:{os.environ['DB_PASSWORD']}@{os.environ['DB_HOST']}"
    f":{os.environ.get('DB_PORT', '5432')}"
    f"/{os.environ['DB_NAME']}"
)

adapter = PostgreSQLAdapter(DATABASE_URL)

deps.init(HRISService(
    employees=SQLEmployeeRepository(adapter),
    contracts=SQLContractRepository(adapter),
    vacations=SQLVacationRepository(adapter),
))

app = FastAPI(title="Flink HRIS API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://172.28.80.191:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.on_event("startup")
async def startup():
    await adapter.init_db()
