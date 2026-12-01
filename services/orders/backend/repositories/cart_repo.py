# File: cart_repo.py
# Description: Read and update saved carts and cart items in SQLite.
# Author: NexusLocker project team (individual author unlisted)

# Functions to operate on the Cart data in the database
from contextlib import closing
from backend.repositories.db import get_db
from backend.models.cart import Cart, CartItem


def initializeCart(userId):
    # Create an empty cart row in the database assigned to the user's userId
    with closing(get_db()) as connection:
        with connection:
            connection.execute(
                "INSERT INTO carts (user_id) VALUES (?) ON CONFLICT(user_id) DO NOTHING",
                (userId,),
            )
    return True


def getByUserId(userId):
    # Check the cart table in the database for a row with a matching userId,
    # then copy the data into a Cart object.
    with closing(get_db()) as connection:
        with connection:
            connection.execute("BEGIN")
            row = connection.execute(
                "SELECT cart_id, user_id, version FROM carts WHERE user_id = ?", (userId,),
            ).fetchone()
            if row is None:
                return None
            rows = connection.execute(
                "SELECT cart_item_id, product_id, quantity FROM cart_items WHERE cart_id = ? ORDER BY product_id",
                (row[0],),
            ).fetchall()
    cart = Cart(row[0], row[1], [CartItem(*item) for item in rows])
    cart.version = row[2]
    return cart


def updateCart(cartId, cart):
    # Find the row in the cart table with the specified cartId and insert the Data
    # from the passed Cart object
    items = cart.getCartItems()
    if len({item.getProductId() for item in items}) != len(items):
        raise ValueError("Combine duplicate cart products")
    with closing(get_db()) as connection:
        with connection:
            changed = connection.execute(
                "UPDATE carts SET version = version + 1 WHERE cart_id = ? AND user_id = ? AND version = ?",
                (cartId, cart.getUserId(), cart.version),
            ).rowcount
            if not changed:
                raise ValueError("Cart changed. Reload it and try again")
            productIds = [item.getProductId() for item in items]
            if productIds:
                placeholders = ','.join('?' for _ in productIds)
                connection.execute(
                    f"DELETE FROM cart_items WHERE cart_id = ? AND product_id NOT IN ({placeholders})",
                    (cartId, *productIds),
                )
            else:
                connection.execute("DELETE FROM cart_items WHERE cart_id = ?", (cartId,))
            connection.executemany(
                """INSERT INTO cart_items(cart_id, product_id, quantity) VALUES (?, ?, ?)
                   ON CONFLICT(cart_id, product_id) DO UPDATE SET quantity = excluded.quantity""",
                [(cartId, item.getProductId(), item.getQuantity()) for item in items],
            )
    cart.version += 1
    return True


def deleteCart(cartId):
    # Find the row in the cart table with the specified cartId and delete the row
    with closing(get_db()) as connection:
        with connection:
            changed = connection.execute("DELETE FROM carts WHERE cart_id = ?", (cartId,)).rowcount
    return changed > 0
