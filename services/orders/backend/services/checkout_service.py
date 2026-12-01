# File: checkout_service.py
# Description: Manage cart updates and coordinate inventory reservations during checkout.
# Author: NexusLocker project team (individual author unlisted)

# Checkout-related service functions to bridge api functions to database functions,
# ensuring the front-facing routes never touch the database

from backend.clients.catalog_client import getProduct, reserveInventory, commitReservation
from backend.errors import CatalogRequestError, CatalogUnavailableError, ProductNotFoundError
from backend.models.cart import Cart, CartItem
from backend.repositories.cart_repo import initializeCart, getByUserId, updateCart
from backend.repositories import order_repo


# Spencer
def validateCart(cart: Cart):
    # Check cart to validate items, stock
    # Checks: Cart contains items; every quantity is valid;
    # every product still exists; enough stock remains;
    items = cart.getCartItems()
    if not items:
        raise ValueError("Cart contains no items")

    quantities = {}
    for item in items:
        productId = item.getProductId()
        quantity = item.getQuantity()
        if type(productId) is not int or productId < 1:
            raise ValueError("Product ID must be a positive integer")
        if type(quantity) is not int or quantity < 1:
            raise ValueError("Quantity must be a positive integer")
        quantities[productId] = quantities.get(productId, 0) + quantity

    for productId, quantity in quantities.items():
        product = getProduct(productId)
        if quantity > product["stock"]:
            raise ValueError("Item has insufficient stock")
    return True


# Spencer
def checkout(userId, idempotencyKey):
    # Get user's cart and checkout out using validateCart and repo functions
    # Checks: User is authenticated by the route; load their cart; validate it;
    # create an order, commit its reservation, and clear the cart.
    # Reservations validate and deduct stock. Orders saves its own transaction.
    if not isinstance(idempotencyKey, str) or not 1 <= len(idempotencyKey.strip()) <= 128:
        raise ValueError("A nonempty Idempotency-Key of at most 128 characters is required")

    record = order_repo.createOrGetCheckout(userId, idempotencyKey.strip())
    try:
        return recoverCheckout(record["checkout_id"])
    except CatalogUnavailableError:
        # Keep the saved ID: the catalog request may already have succeeded.
        return getCheckout(record["checkout_id"], userId)


# Spencer
def addToCart(product, amount, userId):
    # Get user's cart, add the amount of the specified product to the Cart object,
    # validate the Cart and update the user's Cart in the database

    # Checks: Quantity is a positive integer; product exists;
    # combined cart quantity does not exceed stock.
    if not product:
        raise ValueError("Product does not exist")
    if type(amount) is not int or amount < 1:
        raise ValueError("Amount must not be less than 1")

    # Catalog HTTP responses are dictionaries. A Product object is also accepted.
    if isinstance(product, dict):
        product_id = product.get("id")
    else:
        product_id = product.getId()
    if type(product_id) is not int or product_id < 1:
        raise ValueError("Product ID must be a positive integer")

    user_cart = getByUserId(userId)
    if not user_cart:
        initializeCart(userId)
        user_cart = getByUserId(userId)

    existingItem = next((
        item for item in user_cart.getCartItems()
        if item.getProductId() == product_id
    ), None)

    if existingItem is not None:
        existingItem.updateQuantity(existingItem.getQuantity() + amount)
    else:
        cart_item = CartItem(id=None, product_id=product_id, quantity=amount)
        user_cart.addItem(cart_item)

    validateCart(user_cart)
    updateCart(user_cart.getId(), user_cart)
    return True


def getCheckout(checkoutId, userId):
    record = order_repo.getCheckoutById(checkoutId)
    if record is None or record["user_id"] != userId:
        return None
    return _checkoutResult(record)


def _checkoutResult(record):
    return {
        "checkout_id": record["checkout_id"],
        "status": record["status"],
        "order_id": record["order_id"],
        "error": record["last_error"],
    }


def recoverCheckout(checkoutId):
    # API retries and the existing worker run this same checkout sequence.
    with order_repo.processingCheckout(checkoutId) as (connection, record):
        if record["status"] in {"completed", "failed"}:
            return _checkoutResult(record)
        if record["status"] == "release_pending":
            raise ValueError("Finish cancellation with the previous implementation")

        try:
            reservation = reserveInventory(checkoutId, record["items"])
            order_repo.addOrder(
                checkoutId, record["user_id"], reservation["items"], connection,
            )
            commitReservation(checkoutId)
        except CatalogRequestError as error:
            if error.statusCode not in {404, 409}:
                raise
            # Catalog owns stock/expiration rules and reports rejected holds.
            order_repo.failCheckout(connection, checkoutId, str(error))
        else:
            order_repo.completeCheckout(connection, record)

        return _checkoutResult(order_repo.getCheckoutRecord(connection, checkoutId))


# Load current product details for the cart UI.
def getCart(userId):
    user_cart = getByUserId(userId)
    if user_cart is None:
        return {"cart_id": None, "cart_items": []}

    items = []
    for item in user_cart.getCartItems():
        try:
            product = getProduct(item.getProductId())
        except CatalogRequestError as error:
            if error.statusCode != 404:
                raise
            product = None
        items.append({**item.getDict(), "product": product})
    return {"cart_id": user_cart.getId(), "cart_items": items}


# Set an existing item's total quantity and persist the change.
def setCartItemQuantity(productId, quantity, userId):
    if type(quantity) is not int or quantity < 1:
        raise ValueError("Quantity must be a positive integer")
    user_cart = getByUserId(userId)
    item = next((
        item for item in user_cart.getCartItems()
        if item.getProductId() == productId
    ), None) if user_cart is not None else None
    if item is None:
        raise ProductNotFoundError("Product is not in your cart")
    item.updateQuantity(quantity)
    validateCart(user_cart)
    updateCart(user_cart.getId(), user_cart)
    return True


# Removal does not require catalog availability, and may leave an empty cart.
def removeFromCart(productId, userId):
    user_cart = getByUserId(userId)
    if user_cart is None:
        return True
    item = next((
        item for item in user_cart.getCartItems()
        if item.getProductId() == productId
    ), None)
    if item is not None:
        user_cart.removeItem(item)
        updateCart(user_cart.getId(), user_cart)
    return True
