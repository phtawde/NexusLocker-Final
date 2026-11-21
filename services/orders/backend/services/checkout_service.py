# Checkout-related service functions to bridge api functions to database functions,
# ensuring the front-facing routes never touch the database

from backend.clients.catalog_client import reserveInventory, commitReservation

# Spencer
def validateCart(Cart):

    # Check cart to validate items, stock and prices
    
    # Checks: Cart contains items; every quantity is valid;
    # every product still exists; enough stock remains; 
    # totals use current database prices.

    return bool

# Spencer
def checkout(email):

    # Get user's cart and checkout out using validateCart and repo functions

    # Checks: User is authenticated by the route; load their cart; validate it;
    # create order, reduce stock, and clear cart within one transaction.

    return bool

# Spencer
def addToCart(product, amount, userId):

    # Get user's cart, add the amount of the specified product to the Cart object,
    # validate the Cart and update the user's Cart in the database

    # Checks: Quantity is a positive integer; product exists;
    # combined cart quantity does not exceed stock.

    return bool