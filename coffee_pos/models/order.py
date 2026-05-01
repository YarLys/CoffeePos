from sqlalchemy import Column, Integer, DateTime, String, ForeignKey, Float, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from models.base import Base
from enum import Enum as PyEnum

class OrderStatus(str, PyEnum):
    NEW = "NEW"
    PAID = "PAID"
    PREPARING = "PREPARING"
    READY = "READY"
    CLOSED = "CLOSED"
    CANCELLED = "CANCELLED"

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    number = Column(Integer, unique=True, index=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(Enum(OrderStatus), default=OrderStatus.NEW)
    total_price = Column(Float, default=0.0)
    bonus_used = Column(Float, default=0.0)
    customer_id = Column(Integer, ForeignKey("clients.id"), nullable=True)
    transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=True)

    client = relationship("Client", back_populates="orders")
    items = relationship("OrderItem", back_populates="order")
    transaction = relationship(
        "Transaction",
        foreign_keys=[transaction_id],
        uselist=False,
        primaryjoin="Order.transaction_id == Transaction.id",
    )
