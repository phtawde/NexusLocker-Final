# Author: NexusLocker project team (individual author unlisted)

# File: checkout_route.py
# Description: Cart and checkout API routes.

from flask import Blueprint, g, jsonify, request, url_for
from backend.services import checkout_service as service

checkout_bp = Blueprint("checkout", __name__, url_prefix="/api")


def _jsonObject():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object")
    return data


@checkout_bp.get("/cart")
def get_cart():
    # Return the signed-in user's cart with current catalog details.
    return jsonify(service.getCart(g.user["user_id"]))


@checkout_bp.post("/cart/items")
def add_cart_item():
    # The service verifies the product and stock using catalog.
    data = _jsonObject()
    service.addToCart(
        {"id": data.get("product_id")},
        data.get("quantity", 1),
        g.user["user_id"],
    )
    return jsonify({"message": "Item added to cart"}), 201


@checkout_bp.patch("/cart/items/<int:product_id>")
def update_cart_item(product_id):
    # Set the total quantity; do not add this number to the existing quantity.
    data = _jsonObject()
    service.setCartItemQuantity(
        product_id, data.get("quantity"), g.user["user_id"],
    )
    return jsonify({"message": "Quantity updated"})


@checkout_bp.delete("/cart/items/<int:product_id>")
def remove_cart_item(product_id):
    # Repeating removal is safe, including when the item is already absent.
    service.removeFromCart(product_id, g.user["user_id"])
    return jsonify({"message": "Item removed from cart"})


@checkout_bp.post("/checkout")
def checkout():
    # Read the cart from the server, not from browser-supplied prices or user IDs.
    result = service.checkout(
        g.user["user_id"], request.headers.get("Idempotency-Key", ""),
    )
    response = jsonify(result)
    response.headers["Location"] = url_for(
        "checkout.get_checkout", checkout_id=result["checkout_id"],
    )
    if result["status"] == "completed":
        return response, 200
    if result["status"] == "failed":
        return response, 409
    response.headers["Retry-After"] = "1"
    return response, 202


@checkout_bp.get("/checkout/<uuid:checkout_id>")
def get_checkout(checkout_id):
    result = service.getCheckout(str(checkout_id), g.user["user_id"])
    if result is None:
        return jsonify({"error": "Checkout not found"}), 404
    return jsonify(result)
