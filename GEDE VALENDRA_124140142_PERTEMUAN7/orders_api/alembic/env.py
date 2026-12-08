import os
from alembic import context
from pyramid.paster import get_appsettings, setup_logging
from sqlalchemy import engine_from_config

from orders_api.models import get_database_url
from orders_api.models.meta import Base

config = context.config
if config.config_file_name:
    setup_logging(config.config_file_name)
target_metadata = Base.metadata


def _resolve_sqlalchemy_url(config_file_name, settings):
    current_url = str(settings.get('sqlalchemy.url', ''))
    is_testing = (
        os.path.basename(config_file_name or '') == 'testing.ini'
        or 'testing.sqlite' in current_url
        or ':memory:' in current_url
    )
    if is_testing:
        return current_url
    return get_database_url()


def run_migrations_offline():
    settings = get_appsettings(config.config_file_name)
    url = _resolve_sqlalchemy_url(config.config_file_name, settings)
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    settings = get_appsettings(config.config_file_name)
    settings['sqlalchemy.url'] = _resolve_sqlalchemy_url(
        config.config_file_name, settings
    )
    connectable = engine_from_config(settings, prefix='sqlalchemy.')

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
