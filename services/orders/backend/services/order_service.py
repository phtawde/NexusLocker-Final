# Order-related service functions to bridge api functions to database functions,
# ensuring the front-facing routes never touch the database

from services.orders.backend.repositories.order_repo import getByEmail, deleteOrderDb, getById, updateOrderDb
from services.orders.backend.models.order import Order

# Seth
def updateOrder(orderId, order):

    return updateOrderDb(orderId, order)

# Seth
def deleteOrder(orderId):

    return deleteOrderDb(orderId)

# Seth
def getOrderById(orderId):

    return getById(orderId)

# Seth
def getOrderByCustomer(email):

    return getByEmail(email)