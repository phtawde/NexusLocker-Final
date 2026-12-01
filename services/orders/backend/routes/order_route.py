# Author: NexusLocker project team (individual author unlisted)

# File: order_route.py
# Description: Retrieve orders belonging to the signed-in user.

from flask import Blueprint, g, jsonify
from backend.services import order_service as service
from backend.errors import OrderNotFoundError

orders_bp = Blueprint("orders", __name__, url_prefix="/api/orders")


@orders_bp.get("")
def get_orders():
    # Derive ownership from the verified session, never from a query parameter.
    orders = service.getOrderByCustomer(g.user["user_id"])
    return jsonify([order.getDict() for order in orders])


@orders_bp.get("/<int:order_id>")
def get_order(order_id):
    order = service.getOrderById(order_id)
    if order.getUserId() != g.user["user_id"]:
        raise OrderNotFoundError(order_id)
    return jsonify(order.getDict())
