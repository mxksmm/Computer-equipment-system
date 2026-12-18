import pytest
from sqlalchemy import text

from app.core.database import SessionLocal


@pytest.mark.asyncio
async def test_postgresql_connection():
    async with SessionLocal() as session:
        result = await session.execute(text("SELECT 1"))

    assert result.scalar_one() == 1
