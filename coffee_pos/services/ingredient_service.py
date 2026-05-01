from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from models import Ingredient, Recipe, MenuItem
from schemas import (
    IngredientCreateDto,
    IngredientUpdateStockDto,
    IngredientResponseDto,
    RecipeItemDto,
    RecipeResponseDto,
)
from exceptions import IngredientNotFoundException, MenuItemNotFoundException


class IngredientService:
    # ── Ingredients ──────────────────────────────────────────────────────────

    async def get_all(self, db: AsyncSession) -> list[IngredientResponseDto]:
        result = await db.execute(select(Ingredient).order_by(Ingredient.id))
        ingredients = result.scalars().all()
        return [self._to_dto(ing) for ing in ingredients]

    async def get_by_id(self, ingredient_id: int, db: AsyncSession) -> IngredientResponseDto:
        result = await db.execute(
            select(Ingredient).where(Ingredient.id == ingredient_id)
        )
        ing = result.scalars().first()
        if not ing:
            raise IngredientNotFoundException(
                f"Ингредиент с ID {ingredient_id} не найден"
            )
        return self._to_dto(ing)

    async def create(
        self, dto: IngredientCreateDto, db: AsyncSession
    ) -> IngredientResponseDto:
        ing = Ingredient(
            name=dto.name,
            unit=dto.unit,
            current_stock=dto.current_stock,
            min_stock=dto.min_stock,
            purchase_price=dto.purchase_price,
        )
        db.add(ing)
        await db.commit()
        await db.refresh(ing)
        return self._to_dto(ing)

    async def update_stock(
        self, ingredient_id: int, dto: IngredientUpdateStockDto, db: AsyncSession
    ) -> IngredientResponseDto:
        result = await db.execute(
            select(Ingredient).where(Ingredient.id == ingredient_id)
        )
        ing = result.scalars().first()
        if not ing:
            raise IngredientNotFoundException(
                f"Ингредиент с ID {ingredient_id} не найден"
            )
        ing.current_stock = max(0.0, ing.current_stock + dto.amount)
        db.add(ing)
        await db.commit()
        await db.refresh(ing)
        return self._to_dto(ing)

    async def get_low_stock(self, db: AsyncSession) -> list[IngredientResponseDto]:
        result = await db.execute(select(Ingredient).order_by(Ingredient.id))
        ingredients = result.scalars().all()
        return [
            self._to_dto(ing)
            for ing in ingredients
            if ing.current_stock <= ing.min_stock
        ]

    # ── Recipes ──────────────────────────────────────────────────────────────

    async def get_recipes_for_item(
        self, menu_item_id: int, db: AsyncSession
    ) -> list[RecipeResponseDto]:
        # Verify menu item exists
        mi_result = await db.execute(
            select(MenuItem).where(MenuItem.id == menu_item_id)
        )
        if not mi_result.scalars().first():
            raise MenuItemNotFoundException(
                f"Позиция меню с ID {menu_item_id} не найдена"
            )

        result = await db.execute(
            select(Recipe).where(Recipe.menu_item_id == menu_item_id)
        )
        recipes = result.scalars().all()

        response = []
        for r in recipes:
            ing_result = await db.execute(
                select(Ingredient).where(Ingredient.id == r.ingredient_id)
            )
            ing = ing_result.scalars().first()
            response.append(
                RecipeResponseDto(
                    id=r.id,
                    menu_item_id=r.menu_item_id,
                    ingredient_id=r.ingredient_id,
                    ingredient_name=ing.name if ing else "—",
                    quantity=r.quantity,
                    unit=r.unit,
                )
            )
        return response

    async def add_recipe_item(
        self, menu_item_id: int, dto: RecipeItemDto, db: AsyncSession
    ) -> RecipeResponseDto:
        # Verify menu item
        mi_result = await db.execute(
            select(MenuItem).where(MenuItem.id == menu_item_id)
        )
        if not mi_result.scalars().first():
            raise MenuItemNotFoundException(
                f"Позиция меню с ID {menu_item_id} не найдена"
            )
        # Verify ingredient
        ing_result = await db.execute(
            select(Ingredient).where(Ingredient.id == dto.ingredient_id)
        )
        ing = ing_result.scalars().first()
        if not ing:
            raise IngredientNotFoundException(
                f"Ингредиент с ID {dto.ingredient_id} не найден"
            )

        recipe = Recipe(
            menu_item_id=menu_item_id,
            ingredient_id=dto.ingredient_id,
            quantity=dto.quantity,
            unit=dto.unit,
        )
        db.add(recipe)
        await db.commit()
        await db.refresh(recipe)
        return RecipeResponseDto(
            id=recipe.id,
            menu_item_id=recipe.menu_item_id,
            ingredient_id=recipe.ingredient_id,
            ingredient_name=ing.name,
            quantity=recipe.quantity,
            unit=recipe.unit,
        )

    async def delete_recipe_item(self, recipe_id: int, db: AsyncSession) -> dict:
        result = await db.execute(select(Recipe).where(Recipe.id == recipe_id))
        recipe = result.scalars().first()
        if not recipe:
            raise IngredientNotFoundException(
                f"Запись рецептуры с ID {recipe_id} не найдена"
            )
        await db.delete(recipe)
        await db.commit()
        return {"message": f"Запись рецептуры с ID {recipe_id} удалена"}

    # ── Helpers ──────────────────────────────────────────────────────────────

    @staticmethod
    def _to_dto(ing: Ingredient) -> IngredientResponseDto:
        return IngredientResponseDto(
            id=ing.id,
            name=ing.name,
            unit=ing.unit,
            current_stock=ing.current_stock,
            min_stock=ing.min_stock,
            purchase_price=ing.purchase_price,
            is_low_stock=ing.current_stock <= ing.min_stock,
        )
