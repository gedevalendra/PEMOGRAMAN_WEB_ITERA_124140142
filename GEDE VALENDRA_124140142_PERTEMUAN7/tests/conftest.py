import pytest
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
import transaction
import webtest

from orders_api import main
from orders_api.models import get_session_factory, get_tm_session
from orders_api.models.meta import Base


@pytest.fixture
def dbengine():
    """Membuat SQLite in-memory engine terisolasi untuk setiap test."""
    engine = create_engine(
        'sqlite:///:memory:',
        connect_args={'check_same_thread': False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def dbsession(dbengine):
    """Menyediakan SQLAlchemy session terkelola transaksi untuk unit test model."""
    session_factory = get_session_factory(dbengine)
    tm = transaction.TransactionManager(explicit=True)
    tm.begin()
    session = get_tm_session(session_factory, tm)
    try:
        yield session
    finally:
        tm.abort()


@pytest.fixture
def testapp(dbengine):
    """Menyediakan WebTest TestApp dengan Pyramid WSGI app dan DB testing terisolasi."""
    app = main(
        {'__file__': 'testing.ini'},
        **{
            'sqlalchemy.url': 'sqlite:///:memory:',
            'dbengine': dbengine,
        },
    )
    return webtest.TestApp(app)
