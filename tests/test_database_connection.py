import pytest
from sqlalchemy import text

from app.core.database import SessionLocal, engine


@pytest.mark.asyncio
async def test_postgresql_connection():
    try:
        async with SessionLocal() as session:
            result = await session.execute(text("SELECT 1"))

        assert result.scalar_one() == 1
    finally:
        await engine.dispose()
