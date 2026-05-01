"""
Скрипт создания таблиц в БД.
Запуск: python create_tables.py
"""
import asyncio
import sys
import os

# Чтобы импорты работали из папки coffee_pos
sys.path.insert(0, os.path.dirname(__file__))

from sqlalchemy.ext.asyncio import create_async_engine
from models.base import Base

# Импортируем все модели, чтобы Base знал о них
import models  # noqa: F401

from config import settings


async def create_tables():
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()
    print("\n✅ Все таблицы успешно созданы.")


if __name__ == "__main__":
    asyncio.run(create_tables())
