# CoffeeManager POS API

Серверный модуль АСУ для управления кофейней. Реализует функцию формирования и проведения заказа клиента, управление меню, складом ингредиентов и программой лояльности.

**Стек:** Python 3.12 · FastAPI 0.115 · SQLAlchemy 2.0 (async) · PostgreSQL · Pydantic v2  
**IDE:** Visual Studio Code 1.99  
**Транслятор:** CPython 3.12.13

---

## Структура проекта

```
coffee_pos/
├── main.py                     # FastAPI-приложение, все маршруты API
├── config.py                   # Настройки подключения к БД (из .env)
├── database.py                 # Асинхронный движок SQLAlchemy
├── exceptions.py               # Пользовательские исключения
├── create_tables.py            # Скрипт создания таблиц в БД
├── seed.py                     # Скрипт загрузки тестовых данных
├── requirements.txt            # Зависимости проекта
├── .env                        # Переменные окружения (не коммитить)
│
├── models/                     # ORM-модели (таблицы PostgreSQL)
│   ├── base.py                 # Базовый класс DeclarativeBase
│   ├── client.py               # Клиент + ClientStatus (ACTIVE/BLOCKED)
│   ├── menu_item.py            # Позиция меню
│   ├── modifier.py             # Модификатор (доп. опция к напитку)
│   ├── ingredient.py           # Ингредиент склада
│   ├── recipe.py               # Рецептура (меню ↔ ингредиент)
│   ├── order.py                # Заказ + OrderStatus
│   ├── order_item.py           # Строка заказа
│   ├── order_item_modifier.py  # Модификаторы строки заказа
│   └── transaction.py          # Транзакция оплаты + PaymentType
│
├── schemas/                    # Pydantic DTO (валидация запросов/ответов)
│   ├── order_schemas.py        # OrderCreateDto, OrderResponseDto
│   ├── customer_schemas.py     # CustomerCreateDto, CustomerResponseDto
│   ├── menu_schemas.py         # MenuItemCreateDto, ModifierResponseDto
│   └── ingredient_schemas.py   # IngredientCreateDto, RecipeItemDto
│
└── services/                   # Бизнес-логика
    ├── order_service.py        # Создание заказа (ключевая функция)
    ├── customer_service.py     # Управление клиентами и бонусами
    ├── menu_service.py         # CRUD меню и модификаторов
    └── ingredient_service.py   # Управление складом и рецептурами
```

---

## Быстрый старт

### 1. Требования

- Python 3.12+
- PostgreSQL 14+ (установлен локально)
- VS Code с расширениями: Python (Pylance), REST Client, SQLTools

### 2. Клонирование и виртуальное окружение

```bash
git clone <repo-url>
cd practice6

python3.12 -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows
```

### 3. Установка зависимостей

```bash
cd coffee_pos
pip install -r requirements.txt
```

### 4. Настройка базы данных

Создать пользователя и БД в PostgreSQL:

```bash
psql postgres -c "CREATE USER coffee_user WITH PASSWORD 'coffee_pass';"
psql postgres -c "CREATE DATABASE coffee_manager OWNER coffee_user;"
psql postgres -c "GRANT ALL PRIVILEGES ON DATABASE coffee_manager TO coffee_user;"
```

Файл `.env` уже настроен:

```env
POSTGRES_USER=coffee_user
POSTGRES_PASSWORD=coffee_pass
POSTGRES_DB=coffee_manager
```

### 5. Создание таблиц

```bash
python create_tables.py
```

Ожидаемый результат: создание 9 таблиц (`clients`, `menu_items`, `modifiers`, `ingredients`, `recipes`, `orders`, `order_items`, `order_item_modifiers`, `transactions`).

### 6. Загрузка тестовых данных

```bash
python seed.py
```

Загружает:
- 3 клиента (с разными балансами бонусов)
- 9 ингредиентов (зерно, молоко, сиропы, стаканы и др.)
- 7 позиций меню (эспрессо, американо, капучино, латте, флэт уайт, горячий шоколад, круассан)
- 5 модификаторов (сиропы, овсяное молоко, двойной эспрессо, сливки)
- 18 записей рецептур

### 7. Запуск сервера

```bash
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

Сервер доступен по адресу: **http://127.0.0.1:8000**  
Swagger UI (интерактивная документация): **http://127.0.0.1:8000/docs**

---

## API эндпоинты

### Заказы

| Метод | Маршрут | Описание |
|-------|---------|---------|
| `POST` | `/api/v1/orders` | Создать заказ |

Пример запроса:
```json
POST /api/v1/orders
{
  "customer_phone": "+79001112233",
  "items": [
    {"menu_item_id": 3, "quantity": 1, "modifiers": [{"modifier_id": 1}]},
    {"menu_item_id": 2, "quantity": 2, "modifiers": []}
  ],
  "use_bonus": false,
  "payment_method": "card"
}
```

Пример ответа:
```json
{
  "id": 1,
  "number": 1776595805,
  "created_at": "2026-04-19T10:50:05Z",
  "total_price": 510.0,
  "status": "PAID",
  "client_name": "Иван Петров",
  "bonus_used": 0.0,
  "items": [
    {"id": 1, "menu_item_name": "Капучино", "quantity": 1, "price": 210.0},
    {"id": 2, "menu_item_name": "Американо", "quantity": 2, "price": 300.0}
  ],
  "message": "Заказ успешно создан"
}
```

### Клиенты

| Метод | Маршрут | Описание |
|-------|---------|---------|
| `GET` | `/api/v1/customers` | Список всех клиентов |
| `GET` | `/api/v1/customers/{id}` | Клиент по ID |
| `GET` | `/api/v1/customers/phone/{phone}` | Клиент по телефону |
| `POST` | `/api/v1/customers` | Зарегистрировать клиента |
| `PATCH` | `/api/v1/customers/{id}` | Обновить данные клиента |
| `POST` | `/api/v1/customers/{id}/bonus` | Начислить бонусы |

### Меню и модификаторы

| Метод | Маршрут | Описание |
|-------|---------|---------|
| `GET` | `/api/v1/menu` | Все позиции меню |
| `GET` | `/api/v1/menu/{id}` | Позиция по ID |
| `POST` | `/api/v1/menu` | Добавить позицию |
| `PATCH` | `/api/v1/menu/{id}` | Обновить позицию |
| `DELETE` | `/api/v1/menu/{id}` | Удалить позицию |
| `GET` | `/api/v1/modifiers` | Все модификаторы |
| `POST` | `/api/v1/modifiers` | Создать модификатор |
| `DELETE` | `/api/v1/modifiers/{id}` | Удалить модификатор |

### Склад и рецептуры

| Метод | Маршрут | Описание |
|-------|---------|---------|
| `GET` | `/api/v1/ingredients` | Все ингредиенты |
| `GET` | `/api/v1/ingredients/low-stock` | Ингредиенты с низким остатком |
| `GET` | `/api/v1/ingredients/{id}` | Ингредиент по ID |
| `POST` | `/api/v1/ingredients` | Добавить ингредиент |
| `PATCH` | `/api/v1/ingredients/{id}/stock` | Обновить остаток (приёмка/списание) |
| `GET` | `/api/v1/menu/{id}/recipe` | Рецептура позиции меню |
| `POST` | `/api/v1/menu/{id}/recipe` | Добавить ингредиент в рецептуру |
| `DELETE` | `/api/v1/recipe/{id}` | Удалить запись рецептуры |

---

## Алгоритм создания заказа

```
POST /api/v1/orders
        │
        ▼
1. Найти клиента по телефону
   └─ не найден → создать как «Гость»
   └─ заблокирован → 404 ClientNotFoundException
        │
        ▼
2. Создать запись Order (статус NEW)
        │
        ▼
3. Для каждой позиции заказа:
   ├─ Проверить доступность MenuItem
   ├─ Рассчитать стоимость + модификаторы
   ├─ Создать OrderItem + OrderItemModifier
   └─ Списать ингредиенты по Recipe
      └─ недостаточно → 400 InsufficientStockException
        │
        ▼
4. Применить бонусы (если use_bonus=true)
   └─ недостаточно → 400 InsufficientBonusException
        │
        ▼
5. Создать Transaction (способ оплаты)
        │
        ▼
6. Зафиксировать Order (статус PAID)
        │
        ▼
7. Вернуть OrderResponseDto (201 Created)
```

---

## Схема базы данных

```
clients ──────────────────────── orders
  id, full_name, phone,            id, number, status,
  bonus_balance, status            total_price, bonus_used,
                                   customer_id → clients.id
                                   transaction_id → transactions.id

menu_items ──── recipes ──── ingredients        orders ──── order_items
  id, name,       id,          id, name,          id          id, order_id,
  category,       menu_item_id unit,                           menu_item_id,
  price,          ingredient_id current_stock,                 price, quantity
  is_available    quantity,    min_stock,
                  unit         purchase_price    order_items ── order_item_modifiers
                                                                  id, order_item_id,
modifiers                      transactions                        modifier_id
  id, name,                      id, amount,
  price_surcharge                payment_type,    modifiers
                                 order_id          id, name,
                                                   price_surcharge
```

---

## Обработка ошибок

| HTTP-код | Исключение | Причина |
|---------|-----------|---------|
| 404 | `ClientNotFoundException` | Клиент заблокирован |
| 404 | `MenuItemNotFoundException` | Позиция меню недоступна или не найдена |
| 404 | `ModifierNotFoundException` | Модификатор не найден |
| 404 | `IngredientNotFoundException` | Ингредиент не найден |
| 400 | `InsufficientBonusException` | Недостаточно бонусов для оплаты |
| 400 | `InsufficientStockException` | Недостаточно ингредиентов на складе |
| 400 | `PaymentFailedException` | Неподдерживаемый способ оплаты |
| 409 | `ValueError` | Клиент с таким телефоном уже существует |
| 500 | `Exception` | Внутренняя ошибка сервера |

---

## Способы оплаты

| Значение | Описание |
|---------|---------|
| `cash` | Наличные |
| `card` | Банковская карта / терминал |
| `sbp` | Система быстрых платежей |
| `bonus` | Полная оплата бонусами |

---

## Зависимости

```
fastapi==0.115.0
uvicorn[standard]==0.32.0
sqlalchemy==2.0.36
asyncpg==0.30.0
pydantic==2.10.0
pydantic-settings==2.6.1
python-dotenv==1.0.1
```
