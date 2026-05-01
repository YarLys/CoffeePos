from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import relationship
from models.base import Base

class Modifier(Base):
    __tablename__ = "modifiers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    price_surcharge = Column(Float, default=0.0)

    order_item_modifiers = relationship("OrderItemModifier", back_populates="modifier")
