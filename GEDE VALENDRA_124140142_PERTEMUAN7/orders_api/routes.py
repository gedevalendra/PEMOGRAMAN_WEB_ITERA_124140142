def includeme(config):
    """Configure routes for OrdersAPI."""
    config.add_route('home', '/')

    # User routes
    config.add_route('api_v1.users', '/api/v1/users')
    config.add_route('api_v1.user', r'/api/v1/users/{id:\d+}')
    config.add_route('api_v1.user_orders', r'/api/v1/users/{id:\d+}/orders')

    # Order routes
    config.add_route('api_v1.orders', '/api/v1/orders')
    config.add_route('api_v1.order', r'/api/v1/orders/{id:\d+}')
