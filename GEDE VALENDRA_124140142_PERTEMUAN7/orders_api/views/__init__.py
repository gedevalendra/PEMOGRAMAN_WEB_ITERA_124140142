# Import views to register them
from .cors import cors_options_view
from .default import home_view
from .notfound import notfound_view
from .user import (
    create_user,
    delete_user,
    get_user,
    get_user_orders,
    get_users,
    update_user,
)
from .order import (
    create_order,
    delete_order,
    get_order,
    get_orders,
    update_order,
)

__all__ = [
    'cors_options_view',
    'home_view',
    'notfound_view',
    'get_users',
    'create_user',
    'get_user',
    'update_user',
    'delete_user',
    'get_user_orders',
    'get_orders',
    'create_order',
    'get_order',
    'update_order',
    'delete_order',
]
