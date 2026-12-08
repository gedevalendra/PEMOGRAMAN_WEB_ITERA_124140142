from orders_api.models.order import Order
from orders_api.models.user import User


def test_user_and_order_relationship(dbsession):
    """Memverifikasi pembuatan model User & Order serta relasi One-to-Many."""
    user = User(
        name='Budi Santoso',
        email='budi.santoso@itera.ac.id',
        phone='081298765432',
    )
    dbsession.add(user)
    dbsession.flush()

    assert user.id is not None
    assert user.created_at is not None
    assert user.is_active is True

    order_1 = Order(
        order_code='ORD-TEST-001',
        item_name='Mouse Wireless',
        quantity=2,
        total_price=350000.0,
        status='pending',
        user_id=user.id,
    )
    order_2 = Order(
        order_code='ORD-TEST-002',
        item_name='USB-C Hub',
        quantity=1,
        total_price=275000.0,
        status='paid',
        user_id=user.id,
    )
    dbsession.add_all([order_1, order_2])
    dbsession.flush()

    assert order_1.id is not None
    assert order_1.created_at is not None
    assert order_1.is_active is True
    assert order_1.user.email == 'budi.santoso@itera.ac.id'
    assert len(user.orders) == 2
    assert {o.order_code for o in user.orders} == {'ORD-TEST-001', 'ORD-TEST-002'}
