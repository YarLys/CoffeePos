from sqlalchemy import Column, Integer, String, Float, Enum
from sqlalchemy.orm import relationship
from models.base import Base
from enum import Enum as PyEnum

class ClientStatus(str, PyEnum):
    ACTIVE = "ACTIVE"
    BLOCKED = "BLOCKED"

class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    phone = Column(String, unique=True, index=True, nullable=False)
    bonus_balance = Column(Float, default=0.0)
    status = Column(Enum(ClientStatus), default=ClientStatus.ACTIVE)

    orders = relationship("Order", back_populates="client")
