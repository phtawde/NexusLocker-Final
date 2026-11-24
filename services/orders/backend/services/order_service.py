# Order-related service functions to bridge api functions to database functions,
# ensuring the front-facing routes never touch the database

from backend.repositories.cart_repo import getByEmail, updateCart
from backend.repositories.order_repo import addOrder, getById, updateOrderDb
from backend.models.cart import Cart
from backend.models.order import Order

# Seth
def updateOrder(orderId, Order):

    # Call updateOrderDb function in order_repo

    return bool

# Seth
def deleteOrder(orderId):

    # Call deleteOrder function in order_repo 

    return bool

# Seth
def getOrderById(orderId):

    # Call getById function in order_repo

    return Order

# Seth
def getOrderByCustomer(email):

    # Call getByEmail function in order_repo

    return Order