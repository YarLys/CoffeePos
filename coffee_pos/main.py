from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from database import get_db
from schemas import (
    OrderCreateDto, OrderResponseDto,
    CustomerCreateDto, CustomerUpdateDto, CustomerResponseDto,
    MenuItemCreateDto, MenuItemUpdateDto, MenuItemResponseDto,
    ModifierCreateDto, ModifierResponseDto,
    IngredientCreateDto, IngredientUpdateStockDto, IngredientResponseDto,
    RecipeItemDto, RecipeResponseDto,
)
from services.order_service import OrderService
from services.customer_service import CustomerService
from services.menu_service import MenuService
from services.ingredient_service import IngredientService
from exceptions import (
    ClientNotFoundException, InsufficientBonusException,
    MenuItemNotFoundException, ModifierNotFoundException,
    IngredientNotFoundException, InsufficientStockException,
    PaymentFailedException,
)
import logging

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="CoffeeManager POS API",
    description="АСУ для управления кофейней: заказы, меню, склад, клиенты",
    version="1.0.0",
)

order_service = OrderService()
customer_service = CustomerService()
menu_service = MenuService()
ingredient_service = IngredientService()


# ── Orders ────────────────────────────────────────────────────────────────────

@app.post("/api/v1/orders", response_model=OrderResponseDto, status_code=201,
          tags=["Заказы"], summary="Создать новый заказ")
async def create_order(dto: OrderCreateDto, db: AsyncSession = Depends(get_db)):
    try:
        result = await order_service.create_order(dto, db)
        return result
    except ClientNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))
    except InsufficientBonusException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except MenuItemNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ModifierNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))
    except IngredientNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))
    except InsufficientStockException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except PaymentFailedException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logging.exception("Ошибка при создании заказа")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


# ── Customers ─────────────────────────────────────────────────────────────────

@app.get("/api/v1/customers", response_model=List[CustomerResponseDto],
         tags=["Клиенты"], summary="Получить список всех клиентов")
async def get_customers(db: AsyncSession = Depends(get_db)):
    return await customer_service.get_all(db)


@app.get("/api/v1/customers/{client_id}", response_model=CustomerResponseDto,
         tags=["Клиенты"], summary="Получить клиента по ID")
async def get_customer(client_id: int, db: AsyncSession = Depends(get_db)):
    try:
        return await customer_service.get_by_id(client_id, db)
    except ClientNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/api/v1/customers/phone/{phone}", response_model=CustomerResponseDto,
         tags=["Клиенты"], summary="Найти клиента по номеру телефона")
async def get_customer_by_phone(phone: str, db: AsyncSession = Depends(get_db)):
    try:
        return await customer_service.get_by_phone(phone, db)
    except ClientNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/api/v1/customers", response_model=CustomerResponseDto, status_code=201,
          tags=["Клиенты"], summary="Зарегистрировать нового клиента")
async def create_customer(dto: CustomerCreateDto, db: AsyncSession = Depends(get_db)):
    try:
        return await customer_service.create(dto, db)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@app.patch("/api/v1/customers/{client_id}", response_model=CustomerResponseDto,
           tags=["Клиенты"], summary="Обновить данные клиента")
async def update_customer(
    client_id: int, dto: CustomerUpdateDto, db: AsyncSession = Depends(get_db)
):
    try:
        return await customer_service.update(client_id, dto, db)
    except ClientNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/v1/customers/{client_id}/bonus", response_model=CustomerResponseDto,
          tags=["Клиенты"], summary="Начислить бонусы клиенту")
async def add_bonus(
    client_id: int, amount: float, db: AsyncSession = Depends(get_db)
):
    try:
        return await customer_service.add_bonus(client_id, amount, db)
    except ClientNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ── Menu Items ────────────────────────────────────────────────────────────────

@app.get("/api/v1/menu", response_model=List[MenuItemResponseDto],
         tags=["Меню"], summary="Получить все позиции меню")
async def get_menu(db: AsyncSession = Depends(get_db)):
    return await menu_service.get_all_items(db)


@app.get("/api/v1/menu/{item_id}", response_model=MenuItemResponseDto,
         tags=["Меню"], summary="Получить позицию меню по ID")
async def get_menu_item(item_id: int, db: AsyncSession = Depends(get_db)):
    try:
        return await menu_service.get_item(item_id, db)
    except MenuItemNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/api/v1/menu", response_model=MenuItemResponseDto, status_code=201,
          tags=["Меню"], summary="Добавить позицию в меню")
async def create_menu_item(dto: MenuItemCreateDto, db: AsyncSession = Depends(get_db)):
    return await menu_service.create_item(dto, db)


@app.patch("/api/v1/menu/{item_id}", response_model=MenuItemResponseDto,
           tags=["Меню"], summary="Обновить позицию меню")
async def update_menu_item(
    item_id: int, dto: MenuItemUpdateDto, db: AsyncSession = Depends(get_db)
):
    try:
        return await menu_service.update_item(item_id, dto, db)
    except MenuItemNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.delete("/api/v1/menu/{item_id}", tags=["Меню"], summary="Удалить позицию меню")
async def delete_menu_item(item_id: int, db: AsyncSession = Depends(get_db)):
    try:
        return await menu_service.delete_item(item_id, db)
    except MenuItemNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))


# ── Modifiers ─────────────────────────────────────────────────────────────────

@app.get("/api/v1/modifiers", response_model=List[ModifierResponseDto],
         tags=["Модификаторы"], summary="Получить все модификаторы")
async def get_modifiers(db: AsyncSession = Depends(get_db)):
    return await menu_service.get_all_modifiers(db)


@app.post("/api/v1/modifiers", response_model=ModifierResponseDto, status_code=201,
          tags=["Модификаторы"], summary="Создать модификатор")
async def create_modifier(dto: ModifierCreateDto, db: AsyncSession = Depends(get_db)):
    return await menu_service.create_modifier(dto, db)


@app.delete("/api/v1/modifiers/{modifier_id}",
            tags=["Модификаторы"], summary="Удалить модификатор")
async def delete_modifier(modifier_id: int, db: AsyncSession = Depends(get_db)):
    try:
        return await menu_service.delete_modifier(modifier_id, db)
    except ModifierNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))


# ── Ingredients ───────────────────────────────────────────────────────────────

@app.get("/api/v1/ingredients", response_model=List[IngredientResponseDto],
         tags=["Склад"], summary="Получить все ингредиенты")
async def get_ingredients(db: AsyncSession = Depends(get_db)):
    return await ingredient_service.get_all(db)


@app.get("/api/v1/ingredients/low-stock", response_model=List[IngredientResponseDto],
         tags=["Склад"], summary="Ингредиенты с низким остатком")
async def get_low_stock(db: AsyncSession = Depends(get_db)):
    return await ingredient_service.get_low_stock(db)


@app.get("/api/v1/ingredients/{ingredient_id}", response_model=IngredientResponseDto,
         tags=["Склад"], summary="Получить ингредиент по ID")
async def get_ingredient(ingredient_id: int, db: AsyncSession = Depends(get_db)):
    try:
        return await ingredient_service.get_by_id(ingredient_id, db)
    except IngredientNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/api/v1/ingredients", response_model=IngredientResponseDto, status_code=201,
          tags=["Склад"], summary="Добавить ингредиент на склад")
async def create_ingredient(
    dto: IngredientCreateDto, db: AsyncSession = Depends(get_db)
):
    return await ingredient_service.create(dto, db)


@app.patch("/api/v1/ingredients/{ingredient_id}/stock",
           response_model=IngredientResponseDto,
           tags=["Склад"], summary="Обновить остаток ингредиента (приёмка / списание)")
async def update_stock(
    ingredient_id: int,
    dto: IngredientUpdateStockDto,
    db: AsyncSession = Depends(get_db),
):
    try:
        return await ingredient_service.update_stock(ingredient_id, dto, db)
    except IngredientNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))


# ── Recipes ───────────────────────────────────────────────────────────────────

@app.get("/api/v1/menu/{item_id}/recipe", response_model=List[RecipeResponseDto],
         tags=["Рецептуры"], summary="Получить рецептуру позиции меню")
async def get_recipe(item_id: int, db: AsyncSession = Depends(get_db)):
    try:
        return await ingredient_service.get_recipes_for_item(item_id, db)
    except MenuItemNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/api/v1/menu/{item_id}/recipe", response_model=RecipeResponseDto,
          status_code=201, tags=["Рецептуры"],
          summary="Добавить ингредиент в рецептуру позиции меню")
async def add_recipe_item(
    item_id: int, dto: RecipeItemDto, db: AsyncSession = Depends(get_db)
):
    try:
        return await ingredient_service.add_recipe_item(item_id, dto, db)
    except (MenuItemNotFoundException, IngredientNotFoundException) as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.delete("/api/v1/recipe/{recipe_id}",
            tags=["Рецептуры"], summary="Удалить запись рецептуры")
async def delete_recipe_item(recipe_id: int, db: AsyncSession = Depends(get_db)):
    try:
        return await ingredient_service.delete_recipe_item(recipe_id, db)
    except IngredientNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))


# ── Health ────────────────────────────────────────────────────────────────────

@app.get("/", tags=["Служебные"], summary="Проверка работоспособности API")
async def root():
    return {"message": "CoffeeManager POS API работает", "version": "1.0.0"}
