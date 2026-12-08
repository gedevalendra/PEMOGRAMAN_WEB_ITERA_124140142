import sys
import transaction
from pyramid.paster import get_appsettings, setup_logging
from sqlalchemy import engine_from_config

from ..models import get_database_url, get_session_factory, get_tm_session
from ..models.order import Order
from ..models.user import User


def main(argv=sys.argv):
    config_uri = argv[1] if len(argv) > 1 else 'development.ini'
    setup_logging(config_uri)
    settings = get_appsettings(config_uri)

    # Gunakan PostgreSQL dari .env kecuali jika dijalankan dengan testing.ini
    if 'testing.ini' not in config_uri:
        settings['sqlalchemy.url'] = get_database_url()

    engine = engine_from_config(settings, 'sqlalchemy.')
    session_factory = get_session_factory(engine)

    with transaction.manager:
        dbsession = get_tm_session(session_factory, transaction.manager)

        seed_users = [
            {
                'name': 'Gede Valendra',
                'email': 'gede.valendra@itera.ac.id',
                'phone': '081234567890',
                'is_active': True,
            },
            {
                'name': 'Siti Rahmawati',
                'email': 'siti.rahmawati@itera.ac.id',
                'phone': '082345678901',
                'is_active': True,
            },
        ]

        user_map = {}
        for item in seed_users:
            existing = dbsession.query(User).filter_by(email=item['email']).first()
            if not existing:
                existing = User(**item)
                dbsession.add(existing)
                dbsession.flush()
            user_map[item['email']] = existing

        seed_orders = [
            {
                'order_code': 'ORD-2026-001',
                'item_name': 'Laptop Ultrabook 14"',
                'quantity': 1,
                'total_price': 12500000.0,
                'status': 'paid',
                'notes': 'Pengiriman dengan asuransi',
                'is_active': True,
                'user_id': user_map['gede.valendra@itera.ac.id'].id,
            },
            {
                'order_code': 'ORD-2026-002',
                'item_name': 'Mechanical Keyboard 75%',
                'quantity': 2,
                'total_price': 1500000.0,
                'status': 'pending',
                'notes': 'Switch tactile',
                'is_active': True,
                'user_id': user_map['gede.valendra@itera.ac.id'].id,
            },
            {
                'order_code': 'ORD-2026-003',
                'item_name': 'Monitor IPS 27 inch',
                'quantity': 1,
                'total_price': 3400000.0,
                'status': 'shipped',
                'notes': 'Packing kayu',
                'is_active': True,
                'user_id': user_map['siti.rahmawati@itera.ac.id'].id,
            },
        ]

        for item in seed_orders:
            if not dbsession.query(Order).filter_by(order_code=item['order_code']).first():
                dbsession.add(Order(**item))

        print('Seeding users & orders berhasil dijalankan.')


if __name__ == '__main__':
    main()
