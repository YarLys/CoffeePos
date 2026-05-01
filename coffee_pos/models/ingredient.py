from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import relationship
from models.base import Base

class Ingredient(Base):
    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    unit = Column(String, nullable=False)
    current_stock = Column(Float, default=0.0)
    min_stock = Column(Float, default=0.0)
    purchase_price = Column(Float, nullable=False)

    recipes = relationship("Recipe", back_populates="ingredient")
