# File: reservation_repo.py
# Description: Atomic inventory holds and "idempotent" reservation state changes.
# Author: Prashant Tawde
# Disclaimer: Since this is a complex script, I have documented each piece of the
#             code. The excessive amount comments is intentional, and not a mistake.

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

from backend.repositories.db import get_db
from backend.errors import (
    ProductNotFoundError,
    ReservationNotFoundError,
    ReservationConflictError,
    InsufficientStockError,
)

TIME_FORMAT = "%Y-%m-%d %H:%M:%S"

# Return current timestamp in TIME_FORMAT
def timestamp():
    return datetime.now(timezone.utc).strftime(TIME_FORMAT)


# Transaction context manager so that cleanup always happens
# safely for multiple coordinated database transactions
@contextmanager
def transaction():
    connection = get_db()

    try:
        # Allow 10 seconds for connection before reporting as busy
        connection.execute("PRAGMA busy_timeout = 10000")

        # Start transaction, reserving writing around inventory 
        connection.execute("BEGIN IMMEDIATE")

        # Hand off connection to the code inside "with transaction"
        yield connection

        # If code block is successful, save the changes
        connection.commit()

    # If code block is interrupted, rollback the changes
    except BaseException:
        connection.rollback()
        raise

    # After try or except is finished, close the connection.
    finally:
        connection.close()


# Read current transaction by using existing connection.
def getRecord(connection, checkoutId):

    # Load reservation
    row = connection.execute(
        """SELECT checkout_id, reservation_status, created_at, expires_at
           FROM reservations WHERE checkout_id = ?""", (checkoutId,),
    ).fetchone()

    if row is None:
        return None

    # Load reservation's products
    rows = connection.execute(
        """SELECT product_id, quantity, product_name, unit_price_cents
           FROM reservation_items WHERE checkout_id = ? ORDER BY product_id""",
        (checkoutId,),
    ).fetchall()

    # Combine into a dict
    return {
        "checkout_id": row[0], "status": row[1],
        "created_at": row[2], "expires_at": row[3],
        "items": [dict(zip(
            ("product_id", "quantity", "product_name", "unit_price_cents"), item
        )) for item in rows],
    }


# Restores inventory for a released or expired reservation
def restoreStock(connection, checkoutId, status):
    # Can only be used for "released" or "expired" statuses
    if status not in ("released", "expired"):
        raise ValueError("Stock may only be restored for release or expiration")

    # If the reservation still holds stock, change status
    changed = connection.execute(
        """UPDATE reservations SET reservation_status = ?
           WHERE checkout_id = ? AND reservation_status = 'reserved'""",
        (status, checkoutId),
    ).rowcount

    # If reservation weas already released/expired/committed don't restore
    if not changed:
        return False

    # Add each product's quantity back to available stock
    for productId, quantity in connection.execute(
        "SELECT product_id, quantity FROM reservation_items WHERE checkout_id = ?",
        (checkoutId,),
    ).fetchall():
        connection.execute(
            "UPDATE products SET stock = stock + ? WHERE product_id = ?",
            (quantity, productId),
        )

    return True


# Find expired reservations in the current transaction
def expireDue(connection):
    # Find reservations that are expired and still hold inventory
    due = connection.execute(
        """SELECT checkout_id FROM reservations
           WHERE reservation_status = 'reserved' AND expires_at <= ?""",
        (timestamp(),),
    ).fetchall()

    # Restore the expired holds' inventory
    for (checkoutId,) in due:
        restoreStock(connection, checkoutId, "expired")

    return len(due)


# Reserve all requested products for "X" number of minutes
def reserve(checkoutId, items, holdMinutes=15):
    # Minutes must be a whole number from 1 to 1440 (one day)
    if type(holdMinutes) is not int or not 1 <= holdMinutes <= 1440:
        raise ValueError("holdMinutes must be an integer from 1 to 1440")

    # Restores expired holds in other transactions
    expireReservations()

    # Execute under the transaction context manager
    with transaction() as connection:
        existing = getRecord(connection, checkoutId)

        if existing is not None:
            # If checkout ID exists, create list of both for comparison
            previousItems = [(x["product_id"], x["quantity"]) for x in existing["items"]]
            requestedItems = sorted((x["product_id"], x["quantity"]) for x in items)

            # Rejects use of already used checkout ID if the lists don't match
            if previousItems != requestedItems:
                raise ReservationConflictError("Checkout ID already belongs to different items")

            # Rejects use of expired or released checkouts
            if existing["status"] not in ("reserved", "committed"):
                raise ReservationConflictError(
                    f"Reservation is {existing['status']}; start a new checkout"
                )

            # Return the existing reservation for the checkout ID instead of re-reserving
            return existing

        # If new checkoutID, get creation time
        now = datetime.now(timezone.utc)

        # Calculate expiration time and create new reservation row
        connection.execute(
            """INSERT INTO reservations(checkout_id, created_at, expires_at)
               VALUES (?, ?, ?)""",
            (checkoutId, now.strftime(TIME_FORMAT),
             (now + timedelta(minutes=holdMinutes)).strftime(TIME_FORMAT)),
        )

        # Process products in a specific order
        for item in sorted(items, key=lambda item: item["product_id"]):
            productId, quantity = item["product_id"], item["quantity"]

            # Get the product's "authoritative" name and price from the catalog
            # SQLite database since there are varying names across the SQL and
            # NoSQL databases.
            row = connection.execute(
                "SELECT name, price_cents FROM products WHERE product_id = ?",
                (productId,),
            ).fetchone()

            # Abort if missing
            if row is None:
                raise ProductNotFoundError(f"Product {productId} not found")

            # Only deduct stock if enough remains after deduction
            changed = connection.execute(
                """UPDATE products SET stock = stock - ?
                   WHERE product_id = ? AND stock >= ?""",
                (quantity, productId, quantity),
            ).rowcount

            # Roll back entire transaction if there isn't enough stock to deduct
            if not changed:
                raise InsufficientStockError(f"Not enough stock for product {productId}")

            # Insert the reservation item with quantity, product name, and current price
            connection.execute(
                """INSERT INTO reservation_items
                   (checkout_id, product_id, quantity, product_name, unit_price_cents)
                   VALUES (?, ?, ?, ?, ?)""",
                (checkoutId, productId, quantity, row[0], row[1]),
            )

        # Return the record of the finished reservation
        return getRecord(connection, checkoutId)


# Get a reservation's current state by id
def getById(checkoutId):
    # Process expiration loading the requested reservation's state
    with transaction() as connection:
        expireDue(connection)
        record = getRecord(connection, checkoutId)

    # Ensure expiration cleanup commits if transaction abandoned
    if record is None:
        raise ReservationNotFoundError("Reservation not found")
    
    return record


# Change a reservation's status to commit or release
def changeStatus(checkoutId, action):
    # Can only be used for "commit" or "release" statuses
    if action not in ("commit", "release"):
        raise ValueError("Unknown reservation action")
    
    error = None

    # Execute under the transaction context manager
    with transaction() as connection:
        # Restore expired holds
        expireDue(connection)
        
        # Get reservation's current state
        record = getRecord(connection, checkoutId)

        # Store missing reservation error but don't raise. See below as to why
        if record is None:
            error = ReservationNotFoundError("Reservation not found")

        elif action == "commit":
            # If requested reservation is still held
            if record["status"] == "reserved":
                connection.execute(
                    """UPDATE reservations SET reservation_status = 'committed'
                       WHERE checkout_id = ?""", (checkoutId,),
                )

            # Change the reservation to committed
            elif record["status"] != "committed":
                error = ReservationConflictError(f"Cannot commit {record['status']} reservation")

        # If the reservation is reserved, release it
        elif record["status"] == "reserved":
            restoreStock(connection, checkoutId, "released")

        # If the reservation is commited, reject release because it has already
        # been converted to an order. 
        elif record["status"] == "committed":
            error = ReservationConflictError("Committed inventory cannot be released")

        # Reload reservation
        result = getRecord(connection, checkoutId) if record is not None else None

    # Raise errors OUTSIDE of the transaction block so that if the 'expireDue()' call
    # at the start of the block has already fixed an expired reservation, those changes
    # aren't rolled back because an error was raised during the transaction
    if error is not None:
        raise error
    
    return result


# Provide a function that only cleans up expired reservations, so that cleanup can be 
# performed independently
def expireReservations():
    with transaction() as connection:
        return expireDue(connection)