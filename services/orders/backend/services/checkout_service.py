# Checkout-related service functions to bridge api functions to database functions,
# ensuring the front-facing routes never touch the database

import datetime
from uuid import uuid4

from backend.clients.catalog_client import getProduct, reserveInventory
from backend.models.cart import Cart, CartItem
from backend.repositories.cart_repo import deleteCart, getByEmail, updateCart
from backend.repositories.order_repo import addOrder

# Spencer
def validateCart(cart: Cart):
    
    # Check cart to validate items, stock
    # Checks: Cart contains items; every quantity is valid;
    # every product still exists; enough stock remains; 
    
    items = cart.getCartItems()
    if not items:
        raise ValueError("Cart contains no items")
    for item in items:
        quantity = item.getQuantity()
        product_id = item.getProductId()
        
        product = getProduct(product_id)
        
        if quantity > product["stock"] or quantity < 1:
            raise ValueError("Invalid Quantity")
    return True

# Spencer
def checkout(email):
    # Get user's cart and checkout out using validateCart and repo functions
    # Checks: User is authenticated by the route; load their cart; validate it;
    # create order, reduce stock, and clear cart within one transaction.
    user_cart = getByEmail(email)
    if not user_cart:
        raise ValueError("Cart not found for user")

    validateCart(user_cart)

    checkoutId = str(uuid4())
    reservation = reserveInventory(checkoutId, user_cart.getCartItems())

    order = addOrder(user_cart)
    deleteCart(user_cart.getId())
    return True

# Spencer
def addToCart(product, amount, email):
    # Get user's cart, add the amount of the specified product to the Cart object,
    # validate the Cart and update the user's Cart in the database

    # Checks: Quantity is a positive integer; product exists;
    # combined cart quantity does not exceed stock.

    if not product:
        raise ValueError("Product does not exist") 

    user_cart = getByEmail(email)
    if not user_cart:
        raise ValueError("Cart not found for user")
    
    product_id = product.getId()
    cart_item = CartItem(product_id = product_id, quantity = amount)
    item_quantity = cart_item.getQuantity()
    if item_quantity > product.getStock() or item_quantity < 1:
        raise ValueError("Item has insufficient amount")

    user_cart.addItem(cart_item)

    validateCart(user_cart)
    updateCart(user_cart.getId(), user_cart)

    return True