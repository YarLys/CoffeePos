from pydantic import BaseModel
from typing import Optional


class CustomerCreateDto(BaseModel):
    full_name: str
    phone: str


class CustomerUpdateDto(BaseModel):
    full_name: Optional[str] = None
    status: Optional[str] = None


class CustomerResponseDto(BaseModel):
    id: int
    full_name: str
    phone: str
    bonus_balance: float
    status: str

    model_config = {"from_attributes": True}
