# Checkout-related service functions to bridge api functions to database functions,
# ensuring the front-facing routes never touch the database

import datetime

from backend.clients.catalog_client import reserveInventory, commitReservation
from services.catalog.backend.services.product_service import getProductById
from services.orders.backend.models.cart import CartItem, Cart
import requests
from services.orders.backend.repositories.cart_repo import deleteCart, getByEmail
from services.orders.backend.repositories.order_repo import addOrder
# Spencer
def validateCart(cart: Cart):
    
    # Check cart to validate items, stock
    # Checks: Cart contains items; every quantity is valid;
    # every product still exists; enough stock remains; 
    
    items = cart.cart_items
    if not items:
        raise ValueError("Cart contains no items")
    for item in items:
        quantity = item.getQuantity()
        product_id = item.getProductId()
        response = requests.get(f"http://catalog:8000/api/products/{product_id}", timeout = 10)

        if response.status_code == 404:
            raise ValueError("Product not found")

        response.raise_for_status()
        product = response.json()
        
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

    response = requests.post("http://catalog:8000/reservations")
    response.raise_for_status()
    reservation = response.json()

    order = addOrder(user_cart)
    deleteCart(user_cart.getId())
    return True

# Spencer
def addToCart(product, amount, userId): 

    # Get user's cart, add the amount of the specified product to the Cart object,
    # validate the Cart and update the user's Cart in the database

    # Checks: Quantity is a positive integer; product exists;
    # combined cart quantity does not exceed stock.

    return bool