# File: order_repo.py
# Description: Persist orders and coordinate durable checkout state in SQLite.
# Author: NexusLocker project team (individual author unlisted)

# Functions to operate on the Order data in the database
from contextlib import closing, contextmanager
from hashlib import sha256
import json
from uuid import uuid4
from decimal import Decimal
from backend.repositories.db import get_db
from backend.models.order import Order, OrderItem
from backend.errors import OrderNotFoundError


# Seth
def addOrder(checkoutId, userId, reservationItems, connection):
    # Insert the passed Cart object's data into a new row in the order table
    # Use the saved catalog reservation snapshot for names and prices.
    subtotal = 0
    for item in reservationItems:
        price = item["unit_price_cents"]
        quantity = item["quantity"]
        if type(price) is not int or price < 0 or type(quantity) is not int or quantity < 1:
            raise ValueError("Invalid reservation price or quantity")
        subtotal += price * quantity
    if not reservationItems or subtotal > 9223372036854775807:
        raise ValueError("Order subtotal does not fit the database")
    existing = connection.execute(
        "SELECT order_id FROM orders WHERE checkout_id = ?", (checkoutId,),
    ).fetchone()
    if existing:
        return existing[0]
    # Create main order record
    cursor = connection.execute(
        "INSERT INTO orders(checkout_id, user_id, subtotal_cents) VALUES (?, ?, ?)",
        (checkoutId, userId, subtotal),
    )
    orderId = cursor.lastrowid
    # Insert cart items into order items table
    connection.executemany(
        """INSERT INTO order_items(order_id, product_id, product_name, quantity, purchase_price_cents)
           VALUES (?, ?, ?, ?, ?)""",
        [(orderId, i["product_id"], i["product_name"], i["quantity"], i["unit_price_cents"])
         for i in reservationItems],
    )
    return orderId


def _toOrder(connection, row):
    items = connection.execute(
        """SELECT order_item_id, order_id, product_id, product_name, quantity, purchase_price_cents
           FROM order_items WHERE order_id = ? ORDER BY order_item_id""", (row[0],),
    ).fetchall()
    # The existing model/API uses dollar amounts. Storage and subtotal math use cents.
    return Order(
        orderId=row[0], checkoutId=row[1], userId=row[2], datePlaced=row[3],
        orderStatus=row[4], subtotal=row[5] / 100,
        orderItems=[OrderItem(*item[:5], purchasePrice=item[5] / 100) for item in items],
    )


# Seth
def getById(orderId):
    # Check the order table in the database for a row with a matching orderId,
    # then copy the data into an Order object.
    with closing(get_db()) as connection:
        with connection:
            connection.execute("BEGIN")
            row = connection.execute("SELECT * FROM orders WHERE order_id = ?", (orderId,)).fetchone()
            if row is None:
                raise OrderNotFoundError(orderId)
            return _toOrder(connection, row)


# Seth
def getByUserId(userId):
    # Check the order table in the database for a row with a matching userId.
    with closing(get_db()) as connection:
        with connection:
            connection.execute("BEGIN")
            rows = connection.execute(
                "SELECT * FROM orders WHERE user_id = ? ORDER BY order_id DESC", (userId,),
            ).fetchall()
            return [_toOrder(connection, row) for row in rows]


# Jose
def updateOrderDb(orderId, order):
    cents = Decimal(str(order.getSubtotal())) * 100
    if not cents.is_finite() or cents < 0 or cents != cents.to_integral_value():
        raise ValueError("Subtotal must be nonnegative whole cents")
    with closing(get_db()) as connection:
        with connection:
            cursor = connection.execute(
                """UPDATE orders SET user_id = ?, date_placed = ?, order_status = ?, subtotal_cents = ?
                   WHERE order_id = ?""",
                (order.getUserId(), order.getDatePlaced(), order.getOrderStatus(), int(cents), orderId),
            )
            return cursor.rowcount == 1


# Jose
def deleteOrderDb(orderId):
    with closing(get_db()) as connection:
        with connection:
            return connection.execute("DELETE FROM orders WHERE order_id = ?", (orderId,)).rowcount == 1


@contextmanager
def transaction():
    with closing(get_db()) as connection:
        connection.execute("PRAGMA busy_timeout = 10000")
        try:
            connection.execute("BEGIN IMMEDIATE")
            yield connection
            connection.commit()
        except BaseException:
            connection.rollback()
            raise


def getCheckoutRecord(connection, checkoutId):
    row = connection.execute(
        """SELECT c.checkout_id, c.user_id, c.checkout_status, c.cart_version,
                  c.last_error, o.order_id
           FROM checkouts c LEFT JOIN orders o ON o.checkout_id = c.checkout_id
           WHERE c.checkout_id = ?""", (checkoutId,),
    ).fetchone()
    if row is None:
        return None
    record = dict(zip(
        ("checkout_id", "user_id", "status", "cart_version", "last_error", "order_id"), row,
    ))
    record["items"] = [dict(zip(("product_id", "quantity"), item)) for item in connection.execute(
        "SELECT product_id, quantity FROM checkout_items WHERE checkout_id = ? ORDER BY product_id",
        (checkoutId,),
    ).fetchall()]
    return record


def getCheckoutById(checkoutId):
    with closing(get_db()) as connection:
        with connection:
            connection.execute("BEGIN")
            return getCheckoutRecord(connection, checkoutId)


def createOrGetCheckout(userId, idempotencyKey):
    with transaction() as connection:
        previous = connection.execute(
            "SELECT checkout_id FROM checkouts WHERE user_id = ? AND idempotency_key = ?",
            (userId, idempotencyKey),
        ).fetchone()
        if previous:
            return getCheckoutRecord(connection, previous[0])
        active = connection.execute(
            """SELECT checkout_id FROM checkouts WHERE user_id = ?
               AND checkout_status NOT IN ('completed', 'failed')""", (userId,),
        ).fetchone()
        if active:
            raise ValueError("A checkout is already in progress. Retry its original key")
        cart = connection.execute(
            "SELECT cart_id, version FROM carts WHERE user_id = ?", (userId,),
        ).fetchone()
        if cart is None:
            raise ValueError("Cart not found for user")
        items = connection.execute(
            "SELECT product_id, quantity FROM cart_items WHERE cart_id = ? ORDER BY product_id", (cart[0],),
        ).fetchall()
        if not 1 <= len(items) <= 100:
            raise ValueError("Cart must contain between 1 and 100 products")
        for productId, quantity in items:
            if type(productId) is not int or productId < 1:
                raise ValueError("Product ID must be a positive integer")
            if type(quantity) is not int or not 1 <= quantity <= 2147483647:
                raise ValueError("Quantity must be a positive signed 32-bit integer")
        checkoutId = str(uuid4())
        requestHash = sha256(json.dumps([cart[1], items]).encode()).hexdigest()
        connection.execute(
            """INSERT INTO checkouts(checkout_id, user_id, idempotency_key, request_hash, cart_version)
               VALUES (?, ?, ?, ?, ?)""", (checkoutId, userId, idempotencyKey, requestHash, cart[1]),
        )
        connection.executemany(
            "INSERT INTO checkout_items(checkout_id, product_id, quantity) VALUES (?, ?, ?)",
            [(checkoutId, productId, quantity) for productId, quantity in items],
        )
        return getCheckoutRecord(connection, checkoutId)


@contextmanager
def processingCheckout(checkoutId):
    # This small-project implementation holds the SQLite write lock during
    # recovery, including bounded HTTP calls. API and worker cannot process
    # the same checkout concurrently. Other orders writes may have to wait.
    with transaction() as connection:
        record = getCheckoutRecord(connection, checkoutId)
        if record is None:
            raise ValueError("Checkout not found")
        yield connection, record


def completeCheckout(connection, record):
    # Only clear a cart whose contents still match the saved checkout version.
    # If the user edited it meanwhile, preserve the cart instead of deleting
    # newer items. An unchanged cart row stays available for future shopping.
    cart = connection.execute(
        "SELECT cart_id, version FROM carts WHERE user_id = ?", (record["user_id"],),
    ).fetchone()
    if cart and cart[1] == record["cart_version"]:
        connection.execute("DELETE FROM cart_items WHERE cart_id = ?", (cart[0],))
        connection.execute("UPDATE carts SET version = version + 1 WHERE cart_id = ?", (cart[0],))
    connection.execute(
        "UPDATE orders SET order_status = 'processing' WHERE checkout_id = ?", (record["checkout_id"],),
    )
    connection.execute(
        """UPDATE checkouts SET checkout_status = 'completed', last_error = NULL,
           next_attempt_at = NULL, updated_at = CURRENT_TIMESTAMP WHERE checkout_id = ?""",
        (record["checkout_id"],),
    )


def failCheckout(connection, checkoutId, message):
    connection.execute(
        "UPDATE orders SET order_status = 'cancelled' WHERE checkout_id = ?", (checkoutId,),
    )
    connection.execute(
        """UPDATE checkouts SET checkout_status = 'failed', last_error = ?,
           next_attempt_at = NULL, updated_at = CURRENT_TIMESTAMP WHERE checkout_id = ?""",
        (message, checkoutId),
    )
