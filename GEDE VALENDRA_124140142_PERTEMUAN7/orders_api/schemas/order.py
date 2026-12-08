from marshmallow import Schema, fields, validate

from .user import UserSummarySchema

VALID_ORDER_STATUSES = ('pending', 'paid', 'shipped', 'completed', 'cancelled')


class OrderSummarySchema(Schema):
    """Ringkasan data order untuk disematkan pada detail User."""

    id = fields.Integer(dump_only=True)
    order_code = fields.String(dump_only=True)
    item_name = fields.String(dump_only=True)
    quantity = fields.Integer(dump_only=True)
    total_price = fields.Float(dump_only=True)
    status = fields.String(dump_only=True)
    created_at = fields.DateTime(dump_only=True)


class OrderSchema(Schema):
    """Schema validasi dan serialisasi data Order."""

    id = fields.Integer(dump_only=True)
    order_code = fields.String(required=True, validate=validate.Length(min=5, max=50))
    item_name = fields.String(required=True, validate=validate.Length(min=2, max=120))
    quantity = fields.Integer(required=True, validate=validate.Range(min=1))
    total_price = fields.Float(required=True, validate=validate.Range(min=0.01))
    status = fields.String(
        validate=validate.OneOf(VALID_ORDER_STATUSES),
        load_default='pending',
    )
    notes = fields.String(validate=validate.Length(max=500), allow_none=True)
    is_active = fields.Boolean()
    user_id = fields.Integer(required=True, validate=validate.Range(min=1))
    user = fields.Nested(UserSummarySchema, dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class OrderCreateSchema(OrderSchema):
    """Schema untuk pembuatan Order baru (POST)."""

    pass


class OrderUpdateSchema(Schema):
    """Schema untuk pembaruan parsial data Order (PUT) tanpa mengubah order_code."""

    item_name = fields.String(validate=validate.Length(min=2, max=120))
    quantity = fields.Integer(validate=validate.Range(min=1))
    total_price = fields.Float(validate=validate.Range(min=0.01))
    status = fields.String(validate=validate.OneOf(VALID_ORDER_STATUSES))
    notes = fields.String(validate=validate.Length(max=500), allow_none=True)
    is_active = fields.Boolean()
    user_id = fields.Integer(validate=validate.Range(min=1))
