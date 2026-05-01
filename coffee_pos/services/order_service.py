from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update
from datetime import datetime
from models import (
    Client, ClientStatus, MenuItem, Modifier, Recipe, Ingredient,
    Order, OrderStatus, OrderItem, OrderItemModifier, Transaction, PaymentType
)
from schemas import OrderCreateDto, OrderResponseDto, OrderItemResponseDto
from exceptions import (
    ClientNotFoundException, InsufficientBonusException, MenuItemNotFoundException,
    ModifierNotFoundException, IngredientNotFoundException, InsufficientStockException,
    PaymentFailedException
)

class OrderService:
    async def create_order(self, dto: OrderCreateDto, db: AsyncSession) -> OrderResponseDto:
        # 1. Найти или создать клиента
        result = await db.execute(select(Client).where(Client.phone == dto.customer_phone))
        client = result.scalars().first()
        if not client:
            client = Client(
                full_name="Гость",
                phone=dto.customer_phone,
                status=ClientStatus.ACTIVE
            )
            db.add(client)
            await db.commit()
            await db.refresh(client)
        elif client.status == ClientStatus.BLOCKED:
            raise ClientNotFoundException("Клиент заблокирован")

        # 2. Создать заказ
        order_number = int(datetime.now().timestamp())
        order = Order(
            number=order_number,
            customer_id=client.id,
            status=OrderStatus.NEW,
            total_price=0.0,
            bonus_used=0.0
        )
        db.add(order)
        await db.flush()  # Получить ID заказа

        total_price = 0.0
        order_items_response = []

        # 3. Обработать позиции заказа
        for item_dto in dto.items:
            # Получить позицию меню
            menu_item_result = await db.execute(
                select(MenuItem).where(MenuItem.id == item_dto.menu_item_id)
            )
            menu_item = menu_item_result.scalars().first()
            if not menu_item or not menu_item.is_available:
                raise MenuItemNotFoundException(f"Позиция меню с ID {item_dto.menu_item_id} недоступна")

            # Рассчитать стоимость с модификаторами
            item_total = menu_item.price
            modifier_ids = [mod.modifier_id for mod in item_dto.modifiers]
            if modifier_ids:
                mod_result = await db.execute(
                    select(Modifier).where(Modifier.id.in_(modifier_ids))
                )
                modifiers = mod_result.scalars().all()
                if len(modifiers) != len(modifier_ids):
                    raise ModifierNotFoundException("Один или несколько модификаторов не найдены")
                for mod in modifiers:
                    item_total += mod.price_surcharge

            line_total = item_total * item_dto.quantity
            total_price += line_total

            # Создать строку заказа
            order_item = OrderItem(
                order_id=order.id,
                menu_item_id=menu_item.id,
                price=line_total,
                quantity=item_dto.quantity
            )
            db.add(order_item)
            await db.flush()

            # Создать связи с модификаторами
            for mod_dto in item_dto.modifiers:
                order_item_mod = OrderItemModifier(
                    order_item_id=order_item.id,
                    modifier_id=mod_dto.modifier_id
                )
                db.add(order_item_mod)

            # Списать ингредиенты
            await self._deduct_ingredients(menu_item.id, item_dto.quantity, db)

            # Подготовить ответ
            order_items_response.append(OrderItemResponseDto(
                id=order_item.id,
                menu_item_name=menu_item.name,
                quantity=order_item.quantity,
                price=order_item.price
            ))

        # 4. Применить бонусы
        bonus_used = 0.0
        if dto.use_bonus:
            if client.bonus_balance < total_price:
                raise InsufficientBonusException("Недостаточно бонусов для оплаты")
            bonus_used = total_price
            client.bonus_balance -= total_price
            db.add(client)

        order.total_price = total_price - bonus_used
        order.bonus_used = bonus_used
        order.status = OrderStatus.PAID
        db.add(order)

        # 5. Создать транзакцию
        payment_type_map = {
            "cash": PaymentType.CASH,
            "card": PaymentType.CARD,
            "sbp": PaymentType.SBP,
            "bonus": PaymentType.BONUS
        }
        payment_type = payment_type_map.get(dto.payment_method)
        if not payment_type:
            raise PaymentFailedException("Неподдерживаемый способ оплаты")

        transaction = Transaction(
            amount=total_price - bonus_used,
            payment_type=payment_type,
            order_id=order.id
        )
        db.add(transaction)
        await db.flush()

        order.transaction_id = transaction.id
        db.add(order)

        await db.commit()
        await db.refresh(order)
        await db.refresh(client)

        return OrderResponseDto(
            id=order.id,
            number=order.number,
            created_at=order.created_at,
            total_price=order.total_price,
            status=order.status.value,
            client_name=client.full_name,
            bonus_used=order.bonus_used,
            items=order_items_response,
            message="Заказ успешно создан"
        )

    async def _deduct_ingredients(self, menu_item_id: int, quantity: int, db: AsyncSession):
        # Получить рецепты
        result = await db.execute(
            select(Recipe).where(Recipe.menu_item_id == menu_item_id)
        )
        recipes = result.scalars().all()

        for recipe in recipes:
            # Получить ингредиент
            ing_result = await db.execute(
                select(Ingredient).where(Ingredient.id == recipe.ingredient_id)
            )
            ingredient = ing_result.scalars().first()
            if not ingredient:
                raise IngredientNotFoundException(f"Ингредиент с ID {recipe.ingredient_id} не найден")

            # Рассчитать количество для списания
            amount_to_deduct = recipe.quantity * quantity

            # Проверить остаток
            if ingredient.current_stock < amount_to_deduct:
                raise InsufficientStockException(
                    f"Недостаточно '{ingredient.name}' на складе. "
                    f"Требуется: {amount_to_deduct}, доступно: {ingredient.current_stock}"
                )

            # Списать
            ingredient.current_stock -= amount_to_deduct
            db.add(ingredient)
