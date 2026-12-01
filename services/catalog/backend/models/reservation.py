# File: reservation.py
# Description: Represent a stock reservation and its line items.
# Author: NexusLocker project team (individual author unlisted)

class Reservation:
    def __init__(self, checkoutId, status, expiresAt, items):
        # Store the reservation's identifier, state, expiration, and items.
        self.checkoutId = checkoutId
        self.status = status
        self.expiresAt = expiresAt
        self.items = items

    def getCheckoutId(self):
        # Return the checkout identifier.
        return self.checkoutId

    def getStatus(self):
        # Return the reservation's current state.
        return self.status

    def getExpiresAt(self):
        # Return the reservation's expiration timestamp.
        return self.expiresAt

    def getItems(self):
        # Return the reserved items.
        return self.items

    def getDict(self):
        # Convert the reservation into an API response dictionary.
        return {
            "checkout_id": self.checkoutId,
            "status": self.status,
            "expires_at": self.expiresAt,
            "items": [item.getDict() for item in self.items],
        }


class ReservationItem:
    def __init__(self, productId, quantity, productName, unitPriceCents):
        # Store the reserved quantity and product details at reservation time.
        self.productId = productId
        self.quantity = quantity
        self.productName = productName
        self.unitPriceCents = unitPriceCents

    def getProductId(self):
        # Return the product identifier.
        return self.productId

    def getQuantity(self):
        # Return the reserved quantity.
        return self.quantity

    def getProductName(self):
        # Return the product name captured during reservation.
        return self.productName

    def getUnitPriceCents(self):
        # Return the unit price captured during reservation.
        return self.unitPriceCents

    def getDict(self):
        # Convert the reserved item into a dictionary.
        return {
            "product_id": self.productId,
            "quantity": self.quantity,
            "product_name": self.productName,
            "unit_price_cents": self.unitPriceCents,
        }