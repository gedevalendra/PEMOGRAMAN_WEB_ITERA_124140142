from typing import List, Optional

from ..models.order import Order


class OrderService:
    """Service layer untuk operasi logika bisnis Order."""

    @staticmethod
    def get_all_orders(
        dbsession,
        user_id: Optional[int] = None,
        status: Optional[str] = None,
    ) -> List[Order]:
        """Mengambil seluruh order aktif, dengan filter opsional user_id dan status."""
        query = dbsession.query(Order).filter(Order.is_active == True)  # noqa: E712
        if user_id is not None:
            query = query.filter(Order.user_id == user_id)
        if status is not None:
            query = query.filter(Order.status == status)
        return query.order_by(Order.id.asc()).all()

    @staticmethod
    def get_order_by_id(dbsession, order_id: int) -> Optional[Order]:
        """Mengambil order berdasarkan ID."""
        return dbsession.get(Order, order_id)

    @staticmethod
    def get_order_by_code(dbsession, order_code: str) -> Optional[Order]:
        """Mengambil order berdasarkan order_code."""
        return dbsession.query(Order).filter(Order.order_code == order_code).first()

    @staticmethod
    def get_orders_by_user(dbsession, user_id: int) -> List[Order]:
        """Mengambil seluruh order aktif milik user tertentu."""
        return (
            dbsession.query(Order)
            .filter(Order.user_id == user_id, Order.is_active == True)  # noqa: E712
            .order_by(Order.id.asc())
            .all()
        )

    @staticmethod
    def create_order(dbsession, order_data: dict) -> Order:
        """Membuat order baru."""
        order = Order(**order_data)
        dbsession.add(order)
        dbsession.flush()
        return order

    @staticmethod
    def update_order(dbsession, order: Order, update_data: dict) -> Order:
        """Memperbarui data order yang sudah ada."""
        for field, value in update_data.items():
            setattr(order, field, value)
        dbsession.add(order)
        dbsession.flush()
        return order

    @staticmethod
    def delete_order(dbsession, order: Order) -> None:
        """Soft delete order (mengubah is_active menjadi False)."""
        order.is_active = False
        dbsession.add(order)
        dbsession.flush()
