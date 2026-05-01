from pydantic import BaseModel
from typing import Optional, List


class ModifierResponseDto(BaseModel):
    id: int
    name: str
    price_surcharge: float

    model_config = {"from_attributes": True}


class ModifierCreateDto(BaseModel):
    name: str
    price_surcharge: float = 0.0


class MenuItemCreateDto(BaseModel):
    name: str
    category: str
    price: float
    description: Optional[str] = None
    image_url: Optional[str] = None
    is_available: bool = True


class MenuItemUpdateDto(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    price: Optional[float] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    is_available: Optional[bool] = None


class MenuItemResponseDto(BaseModel):
    id: int
    name: str
    category: str
    price: float
    description: Optional[str] = None
    image_url: Optional[str] = None
    is_available: bool

    model_config = {"from_attributes": True}
