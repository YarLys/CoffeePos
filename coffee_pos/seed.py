"""
Скрипт наполнения БД тестовыми данными.
Запуск: python seed.py
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import settings
from models import (
    Client, ClientStatus,
    MenuItem,
    Modifier,
    Ingredient,
    Recipe,
)


async def seed():
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with AsyncSessionLocal() as db:
        # ── Клиенты ──────────────────────────────────────────────────────────
        clients = [
            Client(full_name="Иван Петров",    phone="+79001112233", bonus_balance=150.0, status=ClientStatus.ACTIVE),
            Client(full_name="Мария Сидорова", phone="+79004445566", bonus_balance=0.0,   status=ClientStatus.ACTIVE),
            Client(full_name="Алексей Козлов", phone="+79007778899", bonus_balance=500.0, status=ClientStatus.ACTIVE),
        ]
        db.add_all(clients)
        await db.flush()

        # ── Ингредиенты ───────────────────────────────────────────────────────
        espresso   = Ingredient(name="Эспрессо (зерно)",  unit="г",   current_stock=5000.0, min_stock=500.0,  purchase_price=2.5)
        milk       = Ingredient(name="Молоко",             unit="мл",  current_stock=20000.0,min_stock=2000.0, purchase_price=0.08)
        syrup_van  = Ingredient(name="Сироп ванильный",   unit="мл",  current_stock=1500.0, min_stock=200.0,  purchase_price=0.5)
        syrup_car  = Ingredient(name="Сироп карамельный", unit="мл",  current_stock=1500.0, min_stock=200.0,  purchase_price=0.5)
        cream      = Ingredient(name="Сливки 33%",        unit="мл",  current_stock=3000.0, min_stock=300.0,  purchase_price=0.3)
        cocoa      = Ingredient(name="Какао-порошок",     unit="г",   current_stock=800.0,  min_stock=100.0,  purchase_price=1.2)
        cup_s      = Ingredient(name="Стакан 250 мл",     unit="шт",  current_stock=500.0,  min_stock=50.0,   purchase_price=3.0)
        cup_l      = Ingredient(name="Стакан 400 мл",     unit="шт",  current_stock=500.0,  min_stock=50.0,   purchase_price=4.0)
        water      = Ingredient(name="Вода фильтрованная",unit="мл",  current_stock=50000.0,min_stock=5000.0, purchase_price=0.01)

        db.add_all([espresso, milk, syrup_van, syrup_car, cream, cocoa, cup_s, cup_l, water])
        await db.flush()

        # ── Позиции меню ──────────────────────────────────────────────────────
        espresso_item = MenuItem(name="Эспрессо",        category="Кофе",    price=120.0, description="Классический эспрессо 30 мл",          is_available=True)
        americano     = MenuItem(name="Американо",        category="Кофе",    price=150.0, description="Эспрессо + горячая вода 200 мл",        is_available=True)
        cappuccino    = MenuItem(name="Капучино",         category="Кофе",    price=180.0, description="Эспрессо + вспененное молоко 250 мл",   is_available=True)
        latte         = MenuItem(name="Латте",            category="Кофе",    price=200.0, description="Эспрессо + молоко + пенка 350 мл",      is_available=True)
        flat_white    = MenuItem(name="Флэт Уайт",        category="Кофе",    price=210.0, description="Двойной эспрессо + молоко 200 мл",      is_available=True)
        hot_choc      = MenuItem(name="Горячий шоколад",  category="Напитки", price=220.0, description="Молоко + какао 300 мл",                 is_available=True)
        croissant     = MenuItem(name="Круассан",         category="Выпечка", price=130.0, description="Слоёный круассан с маслом",             is_available=True)

        db.add_all([espresso_item, americano, cappuccino, latte, flat_white, hot_choc, croissant])
        await db.flush()

        # ── Модификаторы ──────────────────────────────────────────────────────
        mod_van   = Modifier(name="Сироп ванильный",   price_surcharge=30.0)
        mod_car   = Modifier(name="Сироп карамельный", price_surcharge=30.0)
        mod_oat   = Modifier(name="Овсяное молоко",    price_surcharge=50.0)
        mod_extra = Modifier(name="Двойной эспрессо",  price_surcharge=40.0)
        mod_cream = Modifier(name="Взбитые сливки",    price_surcharge=35.0)

        db.add_all([mod_van, mod_car, mod_oat, mod_extra, mod_cream])
        await db.flush()

        # ── Рецептуры ─────────────────────────────────────────────────────────
        recipes = [
            # Эспрессо
            Recipe(menu_item_id=espresso_item.id, ingredient_id=espresso.id, quantity=9.0,   unit="г"),
            Recipe(menu_item_id=espresso_item.id, ingredient_id=water.id,    quantity=30.0,  unit="мл"),
            Recipe(menu_item_id=espresso_item.id, ingredient_id=cup_s.id,    quantity=1.0,   unit="шт"),
            # Американо
            Recipe(menu_item_id=americano.id,     ingredient_id=espresso.id, quantity=9.0,   unit="г"),
            Recipe(menu_item_id=americano.id,     ingredient_id=water.id,    quantity=200.0, unit="мл"),
            Recipe(menu_item_id=americano.id,     ingredient_id=cup_s.id,    quantity=1.0,   unit="шт"),
            # Капучино
            Recipe(menu_item_id=cappuccino.id,    ingredient_id=espresso.id, quantity=9.0,   unit="г"),
            Recipe(menu_item_id=cappuccino.id,    ingredient_id=milk.id,     quantity=150.0, unit="мл"),
            Recipe(menu_item_id=cappuccino.id,    ingredient_id=cup_s.id,    quantity=1.0,   unit="шт"),
            # Латте
            Recipe(menu_item_id=latte.id,         ingredient_id=espresso.id, quantity=9.0,   unit="г"),
            Recipe(menu_item_id=latte.id,         ingredient_id=milk.id,     quantity=280.0, unit="мл"),
            Recipe(menu_item_id=latte.id,         ingredient_id=cup_l.id,    quantity=1.0,   unit="шт"),
            # Флэт Уайт
            Recipe(menu_item_id=flat_white.id,    ingredient_id=espresso.id, quantity=18.0,  unit="г"),
            Recipe(menu_item_id=flat_white.id,    ingredient_id=milk.id,     quantity=130.0, unit="мл"),
            Recipe(menu_item_id=flat_white.id,    ingredient_id=cup_s.id,    quantity=1.0,   unit="шт"),
            # Горячий шоколад
            Recipe(menu_item_id=hot_choc.id,      ingredient_id=milk.id,     quantity=250.0, unit="мл"),
            Recipe(menu_item_id=hot_choc.id,      ingredient_id=cocoa.id,    quantity=20.0,  unit="г"),
            Recipe(menu_item_id=hot_choc.id,      ingredient_id=cup_s.id,    quantity=1.0,   unit="шт"),
        ]
        db.add_all(recipes)

        await db.commit()

    await engine.dispose()
    print("\n✅ Тестовые данные успешно загружены:")
    print("   • 3 клиента")
    print("   • 9 ингредиентов")
    print("   • 7 позиций меню (6 напитков + 1 выпечка)")
    print("   • 5 модификаторов")
    print("   • 18 записей рецептур")


if __name__ == "__main__":
    asyncio.run(seed())
