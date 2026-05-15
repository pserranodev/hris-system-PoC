import os
from typing import Optional
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine
from sqlalchemy import text

from persistence.port import PersistencePort


class PostgreSQLAdapter(PersistencePort):

    def __init__(self, database_url: str):
        self._engine: AsyncEngine = create_async_engine(database_url)

    async def init_db(self) -> None:
        schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
        with open(schema_path) as f:
            schema = f.read()
        statements = [
            stmt.strip()
            for stmt in schema.split(";")
            if stmt.strip() and not all(l.strip().startswith("--") for l in stmt.strip().splitlines() if l.strip())
        ]
        async with self._engine.begin() as conn:
            for stmt in statements:
                await conn.execute(text(stmt))

    async def execute(self, query: str, params: Optional[dict] = None) -> int:
        """Run a write statement (INSERT/UPDATE/DELETE) that returns no rows. Returns affected row count."""
        async with self._engine.begin() as conn:
            result = await conn.execute(text(query), params or {})
            return result.rowcount

    async def fetch_one(self, query: str, params: Optional[dict] = None) -> Optional[dict]:
        """Run a query expected to return 0 or 1 row (e.g. get_by_id, INSERT … RETURNING *). Returns None if not found."""
        async with self._engine.begin() as conn:
            result = await conn.execute(text(query), params or {})
            row = result.fetchone()
            return dict(row._mapping) if row else None

    async def fetch_all(self, query: str, params: Optional[dict] = None) -> list[dict]:
        """Run a query expected to return 0 or N rows (e.g. list_by_employee). Returns an empty list if none found."""
        async with self._engine.begin() as conn:
            result = await conn.execute(text(query), params or {})
            return [dict(row._mapping) for row in result.fetchall()]