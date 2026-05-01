from pydantic import BaseModel
from typing import Optional


class IngredientCreateDto(BaseModel):
    name: str
    unit: str
    current_stock: float = 0.0
    min_stock: float = 0.0
    purchase_price: float


class IngredientUpdateStockDto(BaseModel):
    amount: float  # positive = restock, negative = manual deduction


class IngredientResponseDto(BaseModel):
    id: int
    name: str
    unit: str
    current_stock: float
    min_stock: float
    purchase_price: float
    is_low_stock: bool = False

    model_config = {"from_attributes": True}


class RecipeItemDto(BaseModel):
    ingredient_id: int
    quantity: float
    unit: str


class RecipeResponseDto(BaseModel):
    id: int
    menu_item_id: int
    ingredient_id: int
    ingredient_name: str
    quantity: float
    unit: str
