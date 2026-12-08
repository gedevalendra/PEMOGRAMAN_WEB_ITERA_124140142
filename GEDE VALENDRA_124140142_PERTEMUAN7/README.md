# Pertemuan 7 — Basis Data: SQLAlchemy, Alembic & Pyramid (`OrdersAPI`)

## Identitas Praktikan

- **Nama**: Gede Valendra
- **NIM**: 124140142
- **Kelas Praktikum**: RB

## Deskripsi Aplikasi

`OrdersAPI` adalah aplikasi backend RESTful API berbasis **Python Pyramid**, **SQLAlchemy ORM**, **Alembic**, **Marshmallow**, dan **PostgreSQL** untuk mengelola data **User** dan **Order**. Arsitektur proyek menerapkan pemisahan tanggung jawab berlapis:

- **`models/`**: Definisi tabel basis data, konvensi penamaan constraint Alembic (`NAMING_CONVENTION`), class abstrak `BaseModel` (`id`, `created_at`, `updated_at`), serta relasi antar entitas.
- **`schemas/`**: Validasi masukan dan serialisasi keluaran JSON menggunakan Marshmallow (`dump_only=True` untuk field read-only, pemisahan schema Create/Update/Detail).
- **`services/`**: Service layer (`UserService`, `OrderService`) yang mengenkapsulasi logika bisnis, query database, dan mekanisme **soft delete** (`is_active = False`).
- **`views/` & `routes.py`**: Endpoint REST API CRUD (`/api/v1/users` dan `/api/v1/orders`) beserta dukungan **CORS** (`NewResponse` subscriber + handler preflight `OPTIONS`).
- **`alembic/`**: Skrip migrasi skema basis data (`upgrade` dan `downgrade`) secara terkontrol.

## Relasi Model (One-to-Many)

Aplikasi memiliki 2 model yang saling berelasi **One-to-Many (`User` 1 ── N `Order`)**:

1. **`User` (`users`)**
   - Kolom: `id`, `name` (indexed), `email` (unique, indexed), `phone`, `is_active`, `created_at`, `updated_at`.
   - Relasi: `orders = relationship('Order', back_populates='user', cascade='all, delete-orphan')`.
2. **`Order` (`orders`)**
   - Kolom: `id`, `order_code` (unique), `item_name` (indexed), `quantity`, `total_price`, `status` (`pending`, `paid`, `shipped`, `completed`, `cancelled`), `notes`, `is_active`, `user_id` (`ForeignKey('users.id', ondelete='RESTRICT')`), `created_at`, `updated_at`.
   - Relasi: `user = relationship('User', back_populates='orders')`.

Saat mengakses `GET /api/v1/users/{id}`, respons menyertakan daftar `orders` aktif milik user tersebut. Saat mengakses `GET /api/v1/orders/{id}`, respons menyertakan ringkasan objek `user` pemilik pesanan.

## Struktur Folder

```text
GEDE VALENDRA_124140142_PERTEMUAN7/
├── .env.example
├── .gitignore
├── MANIFEST.in
├── README.md
├── development.ini
├── production.ini
├── pytest.ini
├── requirements.txt
├── setup.py
├── testing.ini
├── orders_api/
│   ├── __init__.py
│   ├── pshell.py
│   ├── routes.py
│   ├── alembic/
│   │   ├── README
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   │       └── 20261208_a1b6c7720f4c_create_users_and_orders_tables.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── meta.py
│   │   ├── order.py
│   │   └── user.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── order.py
│   │   └── user.py
│   ├── scripts/
│   │   ├── __init__.py
│   │   └── initialize_db.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── order.py
│   │   └── user.py
│   └── views/
│       ├── __init__.py
│       ├── cors.py
│       ├── default.py
│       ├── notfound.py
│       ├── order.py
│       └── user.py
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── test_api_endpoints.py
    └── test_models.py
```

## Instalasi & Konfigurasi `.env`

### 1. Buat Virtual Environment & Instal Dependensi

Jalankan dari direktori `GEDE VALENDRA_124140142_PERTEMUAN7`:

```powershell
python -m venv --system-site-packages venv
.\venv\Scripts\Activate.ps1
python -m pip install -e ".[testing]"
```

> Catatan (Windows): Jika executable seperti `pip.exe` diblokir oleh Windows Smart App Control, gunakan bentuk `python -m pip ...`, `python -m alembic ...`, `python -m pytest ...`, dan `python -m pyramid.scripts.pserve ...`.

### 2. Siapkan Database PostgreSQL

Buat database `orders_api_db` di PostgreSQL:

```sql
CREATE DATABASE orders_api_db;
```

### 3. Konfigurasi File `.env`

Salin `.env.example` menjadi `.env` lalu sesuaikan kredensial PostgreSQL lokal Anda:

```ini
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
DB_NAME=orders_api_db

APP_SECRET=supersecretkey
DEBUG=true
```

## Migrasi Database (Alembic) & Seeding Data Awal

Terapkan migrasi ke database PostgreSQL:

```powershell
# Menerapkan migrasi ke versi terbaru
python -m alembic -c development.ini upgrade head

# (Opsional) Jika menambah/mengubah model dan ingin membuat revisi baru
python -m alembic -c development.ini revision --autogenerate -m "Deskripsi perubahan"

# (Opsional) Rollback migrasi
python -m alembic -c development.ini downgrade base
```

Jalankan script seeding (idempoten, menambahkan 2 user dan 3 order contoh):

```powershell
python -m orders_api.scripts.initialize_db
```

## Menjalankan Server Pyramid

```powershell
python -m pyramid.scripts.pserve development.ini
```

Server akan berjalan di `http://localhost:6543`.

## Daftar Endpoint REST API

### Health Check

| Method | Endpoint | Fungsi | Status Sukses |
|---|---|---|---|
| `GET` | `/` | Status layanan dan daftar endpoint | `200 OK` |

### Users (`/api/v1/users`)

| Method | Endpoint | Fungsi | Status Sukses |
|---|---|---|---|
| `GET` | `/api/v1/users` | Mengambil seluruh user aktif | `200 OK` |
| `POST` | `/api/v1/users` | Membuat user baru (validasi Marshmallow & cek email unik) | `201 Created` |
| `GET` | `/api/v1/users/{id}` | Mengambil detail user aktif beserta daftar `orders` aktif | `200 OK` |
| `PUT` | `/api/v1/users/{id}` | Memperbarui data user aktif secara parsial | `200 OK` |
| `DELETE` | `/api/v1/users/{id}` | Soft delete user (`is_active = False`) | `204 No Content` |
| `GET` | `/api/v1/users/{id}/orders` | Mengambil seluruh order aktif milik user tertentu | `200 OK` |

### Orders (`/api/v1/orders`)

| Method | Endpoint | Fungsi | Status Sukses |
|---|---|---|---|
| `GET` | `/api/v1/orders` | Mengambil seluruh order aktif (opsional: `?user_id=&status=`) | `200 OK` |
| `POST` | `/api/v1/orders` | Membuat order baru (cek `order_code` unik & `user_id` aktif) | `201 Created` |
| `GET` | `/api/v1/orders/{id}` | Mengambil detail order aktif beserta ringkasan `user` | `200 OK` |
| `PUT` | `/api/v1/orders/{id}` | Memperbarui data order aktif secara parsial | `200 OK` |
| `DELETE` | `/api/v1/orders/{id}` | Soft delete order (`is_active = False`) | `204 No Content` |

### Contoh Pengujian Manual (`curl.exe`)

```powershell
# 1. Buat User baru
curl.exe -X POST http://localhost:6543/api/v1/users `
  -H "Content-Type: application/json" `
  -d '{"name":"Budi Santoso","email":"budi@itera.ac.id","phone":"081234567890"}'

# 2. Buat Order baru untuk user_id = 1
curl.exe -X POST http://localhost:6543/api/v1/orders `
  -H "Content-Type: application/json" `
  -d '{"order_code":"ORD-2026-100","item_name":"Mechanical Keyboard","quantity":1,"total_price":850000,"status":"pending","user_id":1}'

# 3. Lihat detail User beserta daftar Order miliknya
curl.exe -X GET http://localhost:6543/api/v1/users/1

# 4. Update status Order
curl.exe -X PUT http://localhost:6543/api/v1/orders/1 `
  -H "Content-Type: application/json" `
  -d '{"status":"paid"}'

# 5. Soft Delete Order
curl.exe -X DELETE http://localhost:6543/api/v1/orders/1
```

## Menjalankan Unit Test (`pytest`)

Pengujian otomatis berjalan terisolasi menggunakan SQLite in-memory (tidak memengaruhi database PostgreSQL development):

```powershell
python -m pytest -v
```

Cakupan pengujian (`tests/`):
- `tests/test_models.py`: Verifikasi model `User`, `Order`, timestamp UTC, default `is_active`, dan relasi One-to-Many SQLAlchemy.
- `tests/test_api_endpoints.py`: Verifikasi health-check & CORS, CRUD lengkap endpoint `/api/v1/users` dan `/api/v1/orders`, endpoint relasi `/api/v1/users/{id}/orders`, validasi Marshmallow (`400 Bad Request`), proteksi duplikasi email & `order_code`, pengecekan foreign key `user_id`, serta `404 Not Found` setelah soft delete.
