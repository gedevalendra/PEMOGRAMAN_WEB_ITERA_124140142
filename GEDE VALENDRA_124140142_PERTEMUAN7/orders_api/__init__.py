import os
from pyramid.config import Configurator
from pyramid.events import NewResponse
from pyramid.renderers import JSON

from .models import get_database_url


def add_cors_headers_response_callback(event):
    """Menambahkan header CORS pada setiap HTTP response."""
    event.response.headers.update({
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Methods': 'POST, GET, DELETE, PUT, OPTIONS',
        'Access-Control-Allow-Headers': 'Origin, Content-Type, Accept, Authorization',
        'Access-Control-Max-Age': '1728000',
    })


def _is_testing_env(global_config, settings):
    ini_file = os.path.basename(str((global_config or {}).get('__file__', '')))
    current_url = str(settings.get('sqlalchemy.url', ''))
    return (
        'dbengine' in settings
        or ini_file == 'testing.ini'
        or 'testing.sqlite' in current_url
        or ':memory:' in current_url
    )


def main(global_config, **settings):
    """This function returns a Pyramid WSGI application."""
    # Jangan timpa koneksi SQLite milik testing.ini / pytest dengan PostgreSQL .env
    if not _is_testing_env(global_config, settings):
        settings['sqlalchemy.url'] = get_database_url()

    with Configurator(settings=settings) as config:
        # Konfigurasi JSON renderer dan CORS
        config.add_renderer('json', JSON(indent=4))
        config.add_subscriber(add_cors_headers_response_callback, NewResponse)
        config.add_route('cors', '/{path:.*}', request_method='OPTIONS')

        # Konfigurasi model, template, dan routes
        config.include('.models')
        config.include('pyramid_jinja2')
        config.include('.routes')
        config.scan()

    return config.make_wsgi_app()
