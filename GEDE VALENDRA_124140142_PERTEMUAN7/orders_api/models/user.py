from sqlalchemy import Boolean, Column, String
from sqlalchemy.orm import relationship

from .base import BaseModel


class User(BaseModel):
    """Model untuk pengguna (pelanggan) yang memiliki banyak pesanan."""

    __tablename__ = 'users'

    name = Column(String(100), nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    phone = Column(String(30), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    # Relasi One-to-Many: satu User memiliki banyak Order
    orders = relationship(
        'Order',
        back_populates='user',
        cascade='all, delete-orphan',
    )

    def __repr__(self):
        return f"<User(name='{self.name}', email='{self.email}')>"
