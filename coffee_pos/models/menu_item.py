from sqlalchemy import Column, Integer, String, Float, Boolean, Text
from sqlalchemy.orm import relationship
from models.base import Base

class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    description = Column(Text)
    image_url = Column(String)
    is_available = Column(Boolean, default=True)

    recipes = relationship("Recipe", back_populates="menu_item")
    order_items = relationship("OrderItem", back_populates="menu_item")
