# File: order_service.py
# Description: Provide order lookup and management operations.
# Author: NexusLocker project team (individual author unlisted)

# Order-related service functions to bridge api functions to database functions,
# ensuring the front-facing routes never touch the database

from backend.repositories.order_repo import getByUserId, deleteOrderDb, getById, updateOrderDb
from backend.models.order import Order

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
def getOrderByCustomer(userId):

    return getByUserId(userId)