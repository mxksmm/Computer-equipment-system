"""Точка входа приложения."""

from fastapi import FastAPI

from app.core.config import settings

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Система учёта компьютерного оборудования.",
    debug=settings.debug,
)


@app.get("/", tags=["Служебные"], summary="Информация о приложении")
async def root() -> dict[str, str]:
    return {
        "application": settings.app_name,
        "version": settings.app_version,
        "status": "running",
    }


@app.get("/health", tags=["Служебные"], summary="Проверка работоспособности")
async def health() -> dict[str, str]:
    return {"status": "ok"}
