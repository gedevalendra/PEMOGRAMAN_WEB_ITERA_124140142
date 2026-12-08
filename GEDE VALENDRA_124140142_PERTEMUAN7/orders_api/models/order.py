from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .base import BaseModel


class Order(BaseModel):
    """Model untuk pesanan yang berelasi dengan satu User."""

    __tablename__ = 'orders'

    order_code = Column(String(50), unique=True, nullable=False)
    item_name = Column(String(120), nullable=False, index=True)
    quantity = Column(Integer, nullable=False, default=1)
    total_price = Column(Float, nullable=False)
    status = Column(String(30), nullable=False, default='pending')
    notes = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    # Foreign key menuju tabel users
    user_id = Column(
        Integer,
        ForeignKey('users.id', ondelete='RESTRICT'),
        nullable=False,
        index=True,
    )

    # Relasi Many-to-One ke User
    user = relationship('User', back_populates='orders')

    def __repr__(self):
        return f"<Order(order_code='{self.order_code}', user_id={self.user_id})>"
