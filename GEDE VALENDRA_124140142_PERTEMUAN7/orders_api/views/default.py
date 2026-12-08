from pyramid.view import view_config


@view_config(route_name='home', request_method='GET', renderer='json')
def home_view(request):
    """Health-check dan informasi layanan OrdersAPI."""
    return {
        'status': 'ok',
        'service': 'OrdersAPI',
        'endpoints': [
            '/api/v1/users',
            '/api/v1/users/{id}',
            '/api/v1/users/{id}/orders',
            '/api/v1/orders',
            '/api/v1/orders/{id}',
        ],
    }
