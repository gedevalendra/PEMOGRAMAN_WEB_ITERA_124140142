from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNoContent, HTTPNotFound
from pyramid.view import view_config

from ..schemas.order import OrderSchema
from ..schemas.user import (
    UserCreateSchema,
    UserDetailSchema,
    UserSchema,
    UserUpdateSchema,
)
from ..services.order import OrderService
from ..services.user import UserService


@view_config(route_name='api_v1.users', request_method='GET', renderer='json')
def get_users(request):
    """Mengambil seluruh user aktif."""
    users = UserService.get_all_users(request.dbsession)
    return UserSchema(many=True).dump(users)


@view_config(route_name='api_v1.users', request_method='POST', renderer='json')
def create_user(request):
    """Membuat user baru setelah validasi Marshmallow dan cek duplikasi email."""
    try:
        payload = request.json_body
    except ValueError:
        raise HTTPBadRequest(json={'errors': {'body': ['Invalid JSON payload']}})

    schema = UserCreateSchema()
    try:
        user_data = schema.load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    if UserService.get_user_by_email(request.dbsession, user_data['email']):
        raise HTTPBadRequest(
            json={'errors': {'email': ['User with this email already exists']}}
        )

    user = UserService.create_user(request.dbsession, user_data)
    request.response.status = 201
    return UserSchema().dump(user)


@view_config(route_name='api_v1.user', request_method='GET', renderer='json')
def get_user(request):
    """Mengambil detail satu user aktif beserta daftar order aktif miliknya."""
    user_id = int(request.matchdict['id'])
    user = UserService.get_user_by_id(request.dbsession, user_id)
    if not user or not user.is_active:
        raise HTTPNotFound()
    return UserDetailSchema().dump(user)


@view_config(route_name='api_v1.user', request_method='PUT', renderer='json')
def update_user(request):
    """Memperbarui data user aktif secara parsial."""
    user_id = int(request.matchdict['id'])
    user = UserService.get_user_by_id(request.dbsession, user_id)
    if not user or not user.is_active:
        raise HTTPNotFound()

    try:
        payload = request.json_body
    except ValueError:
        raise HTTPBadRequest(json={'errors': {'body': ['Invalid JSON payload']}})

    schema = UserUpdateSchema()
    try:
        update_data = schema.load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    if 'email' in update_data and update_data['email'] != user.email:
        if UserService.get_user_by_email(request.dbsession, update_data['email']):
            raise HTTPBadRequest(
                json={'errors': {'email': ['User with this email already exists']}}
            )

    updated_user = UserService.update_user(request.dbsession, user, update_data)
    return UserSchema().dump(updated_user)


@view_config(route_name='api_v1.user', request_method='DELETE')
def delete_user(request):
    """Soft delete user."""
    user_id = int(request.matchdict['id'])
    user = UserService.get_user_by_id(request.dbsession, user_id)
    if not user or not user.is_active:
        raise HTTPNotFound()

    UserService.delete_user(request.dbsession, user)
    return HTTPNoContent()


@view_config(route_name='api_v1.user_orders', request_method='GET', renderer='json')
def get_user_orders(request):
    """Mengambil seluruh order aktif milik user tertentu."""
    user_id = int(request.matchdict['id'])
    user = UserService.get_user_by_id(request.dbsession, user_id)
    if not user or not user.is_active:
        raise HTTPNotFound()

    orders = OrderService.get_orders_by_user(request.dbsession, user_id)
    return OrderSchema(many=True).dump(orders)
