from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNoContent, HTTPNotFound
from pyramid.view import view_config

from ..schemas.order import (
    OrderCreateSchema,
    OrderSchema,
    OrderUpdateSchema,
    VALID_ORDER_STATUSES,
)
from ..services.order import OrderService
from ..services.user import UserService


@view_config(route_name='api_v1.orders', request_method='GET', renderer='json')
def get_orders(request):
    """Mengambil seluruh order aktif dengan filter opsional user_id & status."""
    user_id_param = request.params.get('user_id')
    status_param = request.params.get('status')

    user_id = None
    if user_id_param is not None:
        try:
            user_id = int(user_id_param)
        except ValueError:
            raise HTTPBadRequest(
                json={'errors': {'user_id': ['Must be a valid integer']}}
            )

    if status_param is not None and status_param not in VALID_ORDER_STATUSES:
        raise HTTPBadRequest(
            json={
                'errors': {
                    'status': [
                        f"Must be one of: {', '.join(VALID_ORDER_STATUSES)}"
                    ]
                }
            }
        )

    orders = OrderService.get_all_orders(
        request.dbsession,
        user_id=user_id,
        status=status_param,
    )
    return OrderSchema(many=True).dump(orders)


@view_config(route_name='api_v1.orders', request_method='POST', renderer='json')
def create_order(request):
    """Membuat order baru dengan validasi Marshmallow, cek kode unik, dan relasi user."""
    try:
        payload = request.json_body
    except ValueError:
        raise HTTPBadRequest(json={'errors': {'body': ['Invalid JSON payload']}})

    schema = OrderCreateSchema()
    try:
        order_data = schema.load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    # Cek duplikasi order_code
    if OrderService.get_order_by_code(request.dbsession, order_data['order_code']):
        raise HTTPBadRequest(
            json={'errors': {'order_code': ['Order with this code already exists']}}
        )

    # Pastikan user_id merujuk ke user aktif
    user = UserService.get_user_by_id(request.dbsession, order_data['user_id'])
    if not user or not user.is_active:
        raise HTTPBadRequest(
            json={'errors': {'user_id': ['Active user with this ID does not exist']}}
        )

    order = OrderService.create_order(request.dbsession, order_data)
    request.response.status = 201
    return OrderSchema().dump(order)


@view_config(route_name='api_v1.order', request_method='GET', renderer='json')
def get_order(request):
    """Mengambil detail satu order aktif beserta ringkasan pemilik (user)."""
    order_id = int(request.matchdict['id'])
    order = OrderService.get_order_by_id(request.dbsession, order_id)
    if not order or not order.is_active:
        raise HTTPNotFound()
    return OrderSchema().dump(order)


@view_config(route_name='api_v1.order', request_method='PUT', renderer='json')
def update_order(request):
    """Memperbarui data order aktif secara parsial."""
    order_id = int(request.matchdict['id'])
    order = OrderService.get_order_by_id(request.dbsession, order_id)
    if not order or not order.is_active:
        raise HTTPNotFound()

    try:
        payload = request.json_body
    except ValueError:
        raise HTTPBadRequest(json={'errors': {'body': ['Invalid JSON payload']}})

    schema = OrderUpdateSchema()
    try:
        update_data = schema.load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    if 'user_id' in update_data:
        user = UserService.get_user_by_id(request.dbsession, update_data['user_id'])
        if not user or not user.is_active:
            raise HTTPBadRequest(
                json={
                    'errors': {'user_id': ['Active user with this ID does not exist']}
                }
            )

    updated_order = OrderService.update_order(request.dbsession, order, update_data)
    return OrderSchema().dump(updated_order)


@view_config(route_name='api_v1.order', request_method='DELETE')
def delete_order(request):
    """Soft delete order."""
    order_id = int(request.matchdict['id'])
    order = OrderService.get_order_by_id(request.dbsession, order_id)
    if not order or not order.is_active:
        raise HTTPNotFound()

    OrderService.delete_order(request.dbsession, order)
    return HTTPNoContent()
