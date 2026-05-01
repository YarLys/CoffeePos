from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base

class OrderItemModifier(Base):
    __tablename__ = "order_item_modifiers"

    id = Column(Integer, primary_key=True, index=True)
    order_item_id = Column(Integer, ForeignKey("order_items.id"), nullable=False)
    modifier_id = Column(Integer, ForeignKey("modifiers.id"), nullable=False)

    order_item = relationship("OrderItem", back_populates="modifiers")
    modifier = relationship("Modifier", back_populates="order_item_modifiers")
