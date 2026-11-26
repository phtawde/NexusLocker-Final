# Functions to operate on the Order data in the database

from backend.models.order import Order

# Seth
def addOrder(checkoutId, Cart):

    # Insert the passed Cart object's data into a new row in the order table
    
    return bool

# Seth
def getById(orderId):

    # Check the order table in the database for a row with a matching orderId,
    # then copy the data into an Order object.

    return Order

# Seth
def getByEmail(email):

    # Check the order table in the database for a row with a matching email,
    # then copy the data into an Order object.

    return Order

# Seth
def updateOrderDb(orderId, Order):

    # Find the row in the order table with the specified orderId and insert the data
    # from the passed Order object

    return bool

# Seth
def deleteOrderDb(orderId):

    # Find the row in the order table with the specified orderId and delete the row

    return bool