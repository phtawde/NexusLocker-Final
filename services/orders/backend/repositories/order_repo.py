# Functions to operate on the Order data in the database

from services.orders.backend.repositories.db import get_db
from services.orders.backend.models.order import Order
from services.orders.backend.errors import OrderNotFoundError
# Seth
def addOrder(checkoutId, Cart):

     # Insert the passed Cart object's data into a new row in the order table
    with get_db() as dbConnection:
        cursor = dbConnection.cursor()

        subtotal = 0
        orderItems = []

        # Get the information for each item in cart
        for item in Cart.cart_items:
            cursor.execute("SELECT name, price_cents FROM products WHERE product_id = ?", (item.getProductId(),))
            product = cursor.fetchone()

            if not product:
                return False

            productName = product[0]
            priceCents = product[1]
            quantity = item.getQuantity()
            subtotal += priceCents * quantity
            orderItems.append((item.getProductId(), productName, quantity, priceCents))

        if not orderItems:
            return False

        # Create main order record
        cursor.execute("INSERT INTO orders(checkout_id, user_email, subtotal_cents) VALUES (?, ?, ?)", (checkoutId, Cart.getUserEmail(), subtotal))
        orderId = cursor.lastrowid

        # Insert cart iems into order items table
        for item in orderItems:
                cursor.execute("INSERT INTO order_items(order_id, product_id, product_name, quantity, purchase_price_cents) VALUES(?, ?, ?, ?, ?)", (orderId, *item))

    return True

# Seth
def getById(orderId):

    # Check the order table in the database for a row with a matching orderId,
    with get_db() as dbConnection:
        cursor = dbConnection.cursor()
        cursor.execute("SELECT * FROM orders WHERE order_id = ?", (orderId,))
        row = cursor.fetchone()

    if not row:
        raise OrderNotFoundError(orderId)

    # then copy the data into an Order object.
    order = Order(
        orderId=row[0],
        userEmail=row[2],
        datePlaced=row[3],
        orderStatus=row[4],
        subtotal=row[5],
    )

    return order

# Seth
def getByEmail(email):

    # Check the order table in the database for a row with a matching email.

    with get_db() as dbConnection:
        cursor = dbConnection.cursor()
        cursor.execute("SELECT * FROM orders WHERE user_email = ?", (email,))
        rows = cursor.fetchall()

    orders = []

    for row in rows:
        order = Order(
            orderId=row[0],
            userEmail=row[2],
            datePlaced=row[3],
            orderStatus=row[4],
            subtotal=row[5],
        )

        orders.append(order)

    return orders

# Jose
def updateOrderDb(orderId, order):

    with get_db() as dbConnection:
        cursor = dbConnection.cursor()
        cursor.execute(
            """
            UPDATE orders
            SET user_email = ?, date_placed = ?, order_status = ?, subtotal = ?
            WHERE order_id = ?
            """,
            (
                order.userEmail,
                order.datePlaced,
                order.orderStatus,
                order.subtotal,
                orderId,
            ),
        )

        return cursor.rowcount == 1


# Jose
def deleteOrderDb(orderId):

    with get_db() as dbConnection:
        cursor = dbConnection.cursor()
        cursor.execute(
            "DELETE FROM orders WHERE order_id = ?",
            (orderId,),
        )

        return cursor.rowcount == 1