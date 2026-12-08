from marshmallow import Schema, fields, validate


class UserSummarySchema(Schema):
    """Ringkasan data user untuk disematkan pada respons Order."""

    id = fields.Integer(dump_only=True)
    name = fields.String(dump_only=True)
    email = fields.Email(dump_only=True)


class UserSchema(Schema):
    """Schema validasi dan serialisasi data User."""

    id = fields.Integer(dump_only=True)
    name = fields.String(required=True, validate=validate.Length(min=2, max=100))
    email = fields.Email(required=True, validate=validate.Length(max=120))
    phone = fields.String(validate=validate.Length(min=8, max=30), allow_none=True)
    is_active = fields.Boolean()
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class UserDetailSchema(UserSchema):
    """Schema detail User yang menyertakan daftar Order aktif miliknya."""

    orders = fields.Method('get_active_orders', dump_only=True)

    def get_active_orders(self, obj):
        from .order import OrderSummarySchema

        active_orders = [order for order in obj.orders if order.is_active]
        return OrderSummarySchema(many=True).dump(active_orders)


class UserCreateSchema(UserSchema):
    """Schema untuk pembuatan User baru (POST)."""

    pass


class UserUpdateSchema(Schema):
    """Schema untuk pembaruan parsial data User (PUT)."""

    name = fields.String(validate=validate.Length(min=2, max=100))
    email = fields.Email(validate=validate.Length(max=120))
    phone = fields.String(validate=validate.Length(min=8, max=30), allow_none=True)
    is_active = fields.Boolean()
