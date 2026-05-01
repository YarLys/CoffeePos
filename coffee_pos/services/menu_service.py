from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from models import MenuItem, Modifier
from schemas import (
    MenuItemCreateDto,
    MenuItemUpdateDto,
    MenuItemResponseDto,
    ModifierCreateDto,
    ModifierResponseDto,
)
from exceptions import MenuItemNotFoundException, ModifierNotFoundException


class MenuService:
    # ── Menu Items ──────────────────────────────────────────────────────────

    async def get_all_items(self, db: AsyncSession) -> list[MenuItemResponseDto]:
        result = await db.execute(select(MenuItem).order_by(MenuItem.id))
        items = result.scalars().all()
        return [MenuItemResponseDto.model_validate(item) for item in items]

    async def get_item(self, item_id: int, db: AsyncSession) -> MenuItemResponseDto:
        result = await db.execute(select(MenuItem).where(MenuItem.id == item_id))
        item = result.scalars().first()
        if not item:
            raise MenuItemNotFoundException(f"Позиция меню с ID {item_id} не найдена")
        return MenuItemResponseDto.model_validate(item)

    async def create_item(
        self, dto: MenuItemCreateDto, db: AsyncSession
    ) -> MenuItemResponseDto:
        item = MenuItem(
            name=dto.name,
            category=dto.category,
            price=dto.price,
            description=dto.description,
            image_url=dto.image_url,
            is_available=dto.is_available,
        )
        db.add(item)
        await db.commit()
        await db.refresh(item)
        return MenuItemResponseDto.model_validate(item)

    async def update_item(
        self, item_id: int, dto: MenuItemUpdateDto, db: AsyncSession
    ) -> MenuItemResponseDto:
        result = await db.execute(select(MenuItem).where(MenuItem.id == item_id))
        item = result.scalars().first()
        if not item:
            raise MenuItemNotFoundException(f"Позиция меню с ID {item_id} не найдена")

        if dto.name is not None:
            item.name = dto.name
        if dto.category is not None:
            item.category = dto.category
        if dto.price is not None:
            item.price = dto.price
        if dto.description is not None:
            item.description = dto.description
        if dto.image_url is not None:
            item.image_url = dto.image_url
        if dto.is_available is not None:
            item.is_available = dto.is_available

        db.add(item)
        await db.commit()
        await db.refresh(item)
        return MenuItemResponseDto.model_validate(item)

    async def delete_item(self, item_id: int, db: AsyncSession) -> dict:
        result = await db.execute(select(MenuItem).where(MenuItem.id == item_id))
        item = result.scalars().first()
        if not item:
            raise MenuItemNotFoundException(f"Позиция меню с ID {item_id} не найдена")
        await db.delete(item)
        await db.commit()
        return {"message": f"Позиция меню с ID {item_id} удалена"}

    # ── Modifiers ────────────────────────────────────────────────────────────

    async def get_all_modifiers(self, db: AsyncSession) -> list[ModifierResponseDto]:
        result = await db.execute(select(Modifier).order_by(Modifier.id))
        mods = result.scalars().all()
        return [ModifierResponseDto.model_validate(m) for m in mods]

    async def create_modifier(
        self, dto: ModifierCreateDto, db: AsyncSession
    ) -> ModifierResponseDto:
        mod = Modifier(name=dto.name, price_surcharge=dto.price_surcharge)
        db.add(mod)
        await db.commit()
        await db.refresh(mod)
        return ModifierResponseDto.model_validate(mod)

    async def delete_modifier(self, modifier_id: int, db: AsyncSession) -> dict:
        result = await db.execute(select(Modifier).where(Modifier.id == modifier_id))
        mod = result.scalars().first()
        if not mod:
            raise ModifierNotFoundException(f"Модификатор с ID {modifier_id} не найден")
        await db.delete(mod)
        await db.commit()
        return {"message": f"Модификатор с ID {modifier_id} удалён"}
