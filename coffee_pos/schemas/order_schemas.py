from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class OrderItemModifierDto(BaseModel):
    modifier_id: int

class OrderItemCreateDto(BaseModel):
    menu_item_id: int
    quantity: int
    modifiers: List[OrderItemModifierDto] = []

class OrderCreateDto(BaseModel):
    customer_phone: str
    items: List[OrderItemCreateDto]
    use_bonus: bool = False
    payment_method: str

class OrderItemResponseDto(BaseModel):
    id: int
    menu_item_name: str
    quantity: int
    price: float

class OrderResponseDto(BaseModel):
    id: int
    number: int
    created_at: datetime
    total_price: float
    status: str
    client_name: str
    bonus_used: float
    items: List[OrderItemResponseDto]
    message: str
