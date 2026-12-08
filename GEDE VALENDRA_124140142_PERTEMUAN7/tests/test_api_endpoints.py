def test_home_and_cors(testapp):
    """Memverifikasi endpoint health-check dan header CORS."""
    res = testapp.get('/', status=200)
    assert res.json['status'] == 'ok'
    assert res.json['service'] == 'OrdersAPI'
    assert res.headers['Access-Control-Allow-Origin'] == '*'

    preflight = testapp.options('/api/v1/users', status=200)
    assert 'POST' in preflight.headers['Access-Control-Allow-Methods']


def test_user_crud_lifecycle(testapp):
    """Memverifikasi alur lengkap CRUD User (POST, GET all, GET detail, PUT, DELETE)."""
    # Create User
    create_res = testapp.post_json(
        '/api/v1/users',
        {
            'name': 'Gede Valendra',
            'email': 'gede.valendra@itera.ac.id',
            'phone': '081234567890',
        },
        status=201,
    )
    user = create_res.json
    assert user['id'] is not None
    assert user['name'] == 'Gede Valendra'
    assert user['email'] == 'gede.valendra@itera.ac.id'
    assert user['is_active'] is True

    # Read All Users
    list_res = testapp.get('/api/v1/users', status=200)
    assert len(list_res.json) == 1
    assert list_res.json[0]['email'] == 'gede.valendra@itera.ac.id'

    # Read User Detail (termasuk daftar orders kosong)
    detail_res = testapp.get(f"/api/v1/users/{user['id']}", status=200)
    assert detail_res.json['name'] == 'Gede Valendra'
    assert detail_res.json['orders'] == []

    # Update User secara parsial
    update_res = testapp.put_json(
        f"/api/v1/users/{user['id']}",
        {'name': 'Gede Valendra Updated', 'phone': '081200001111'},
        status=200,
    )
    assert update_res.json['name'] == 'Gede Valendra Updated'
    assert update_res.json['phone'] == '081200001111'

    # Soft Delete User
    testapp.delete(f"/api/v1/users/{user['id']}", status=204)

    # User tidak lagi muncul di GET list maupun GET detail
    assert testapp.get('/api/v1/users', status=200).json == []
    testapp.get(f"/api/v1/users/{user['id']}", status=404)


def test_user_validation_and_duplicate_email(testapp):
    """Memverifikasi validasi Marshmallow dan proteksi email duplikat pada User."""
    # Payload tidak valid (nama terlalu pendek & email invalid)
    bad_res = testapp.post_json(
        '/api/v1/users',
        {'name': 'A', 'email': 'bukan-email'},
        status=400,
    )
    assert 'name' in bad_res.json['errors']
    assert 'email' in bad_res.json['errors']

    # Buat user valid pertama
    testapp.post_json(
        '/api/v1/users',
        {'name': 'Andi Wijaya', 'email': 'andi@itera.ac.id'},
        status=201,
    )

    # Email duplikat harus ditolak dengan 400
    dup_res = testapp.post_json(
        '/api/v1/users',
        {'name': 'Andi Lain', 'email': 'andi@itera.ac.id'},
        status=400,
    )
    assert 'email' in dup_res.json['errors']


def test_order_crud_and_user_relation(testapp):
    """Memverifikasi alur lengkap CRUD Order serta relasinya dengan User."""
    # Buat User pemilik order terlebih dahulu
    user = testapp.post_json(
        '/api/v1/users',
        {'name': 'Siti Rahmawati', 'email': 'siti@itera.ac.id'},
        status=201,
    ).json

    # Create Order
    order_res = testapp.post_json(
        '/api/v1/orders',
        {
            'order_code': 'ORD-2026-101',
            'item_name': 'Laptop Ultrabook',
            'quantity': 1,
            'total_price': 12500000.0,
            'status': 'paid',
            'notes': 'Pengiriman cepat',
            'user_id': user['id'],
        },
        status=201,
    )
    order = order_res.json
    assert order['id'] is not None
    assert order['order_code'] == 'ORD-2026-101'
    assert order['user']['id'] == user['id']
    assert order['user']['email'] == 'siti@itera.ac.id'

    # Read All Orders & filter berdasarkan user_id serta status
    all_orders = testapp.get('/api/v1/orders', status=200).json
    assert len(all_orders) == 1

    filtered = testapp.get(
        f"/api/v1/orders?user_id={user['id']}&status=paid",
        status=200,
    ).json
    assert len(filtered) == 1
    assert filtered[0]['order_code'] == 'ORD-2026-101'

    # Verifikasi relasi dari sisi User (/api/v1/users/{id} & /api/v1/users/{id}/orders)
    user_detail = testapp.get(f"/api/v1/users/{user['id']}", status=200).json
    assert len(user_detail['orders']) == 1
    assert user_detail['orders'][0]['order_code'] == 'ORD-2026-101'

    user_orders = testapp.get(f"/api/v1/users/{user['id']}/orders", status=200).json
    assert len(user_orders) == 1
    assert user_orders[0]['item_name'] == 'Laptop Ultrabook'

    # Read Order Detail
    detail = testapp.get(f"/api/v1/orders/{order['id']}", status=200).json
    assert detail['item_name'] == 'Laptop Ultrabook'
    assert detail['user']['name'] == 'Siti Rahmawati'

    # Update Order secara parsial
    updated = testapp.put_json(
        f"/api/v1/orders/{order['id']}",
        {'status': 'shipped', 'quantity': 2, 'total_price': 25000000.0},
        status=200,
    ).json
    assert updated['status'] == 'shipped'
    assert updated['quantity'] == 2
    assert updated['order_code'] == 'ORD-2026-101'

    # Soft Delete Order
    testapp.delete(f"/api/v1/orders/{order['id']}", status=204)

    # Order tidak lagi muncul di list, detail, maupun relasi user
    assert testapp.get('/api/v1/orders', status=200).json == []
    testapp.get(f"/api/v1/orders/{order['id']}", status=404)
    assert testapp.get(f"/api/v1/users/{user['id']}/orders", status=200).json == []


def test_order_validation_and_foreign_key_guard(testapp):
    """Memverifikasi validasi input Order, kode duplikat, dan pengecekan user_id."""
    # Order dengan user_id yang tidak ada harus mengembalikan 400
    no_user_res = testapp.post_json(
        '/api/v1/orders',
        {
            'order_code': 'ORD-99999',
            'item_name': 'Keyboard',
            'quantity': 1,
            'total_price': 500000.0,
            'user_id': 9999,
        },
        status=400,
    )
    assert 'user_id' in no_user_res.json['errors']

    # Buat user valid
    user = testapp.post_json(
        '/api/v1/users',
        {'name': 'Dewi Lestari', 'email': 'dewi@itera.ac.id'},
        status=201,
    ).json

    # Validasi field Marshmallow (quantity <= 0, total_price <= 0, status invalid)
    invalid_res = testapp.post_json(
        '/api/v1/orders',
        {
            'order_code': '123',
            'item_name': 'X',
            'quantity': 0,
            'total_price': -10,
            'status': 'invalid_status',
            'user_id': user['id'],
        },
        status=400,
    )
    for field in ('order_code', 'item_name', 'quantity', 'total_price', 'status'):
        assert field in invalid_res.json['errors']

    # Proteksi duplikasi order_code
    payload = {
        'order_code': 'ORD-UNIQ-01',
        'item_name': 'Headset Gaming',
        'quantity': 1,
        'total_price': 750000.0,
        'user_id': user['id'],
    }
    testapp.post_json('/api/v1/orders', payload, status=201)
    dup_res = testapp.post_json('/api/v1/orders', payload, status=400)
    assert 'order_code' in dup_res.json['errors']
