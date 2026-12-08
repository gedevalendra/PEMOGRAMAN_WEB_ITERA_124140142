from setuptools import find_packages, setup

requires = [
    'alembic>=1.13.0',
    'marshmallow>=3.19.0,<4.0.0',
    'psycopg2-binary>=2.9.10',
    'pyramid>=2.0.2',
    'pyramid_jinja2>=2.10',
    'pyramid_retry>=2.1.1',
    'pyramid_tm>=2.5',
    'python-dotenv>=1.0.0',
    'SQLAlchemy>=2.0.31',
    'transaction>=4.0',
    'waitress>=3.0.0',
    'zope.sqlalchemy>=3.1',
]

tests_require = [
    'WebTest>=3.0.0',
    'pytest>=7.4.0',
]

setup(
    name='orders_api',
    version='0.1.0',
    description='OrdersAPI - RESTful API User & Order dengan Pyramid, SQLAlchemy, Alembic & Marshmallow',
    packages=find_packages(exclude=['tests']),
    include_package_data=True,
    zip_safe=False,
    extras_require={
        'testing': tests_require,
    },
    install_requires=requires,
    entry_points={
        'paste.app_factory': [
            'main = orders_api:main',
        ],
        'console_scripts': [
            'initialize_orders_api_db = orders_api.scripts.initialize_db:main',
        ],
    },
)
