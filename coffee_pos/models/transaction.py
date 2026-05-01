from sqlalchemy import Column, Integer, DateTime, Float, String, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from models.base import Base
from enum import Enum as PyEnum

class PaymentType(str, PyEnum):
    CASH = "CASH"
    CARD = "CARD"
    SBP = "SBP"
    BONUS = "BONUS"

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    amount = Column(Float, nullable=False)
    payment_type = Column(Enum(PaymentType), nullable=False)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)

    order = relationship(
        "Order",
        foreign_keys=[order_id],
        primaryjoin="Transaction.order_id == Order.id",
    )
