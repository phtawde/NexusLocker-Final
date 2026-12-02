# File: reservation_service.py
# Description: Validate reservation requests and convert database
#              records into Reservation class objects.
# Author: Prashant Tawde

from uuid import UUID
from backend.repositories import reservation_repo as repo
from backend.models.reservation import Reservation, ReservationItem


# Validate and normalize the checkout identifier.
def validateCheckoutId(checkoutId):
    if not isinstance(checkoutId, str):
        raise ValueError("checkout_id must be a UUID string")
    try:
        return str(UUID(checkoutId.strip()))
    except ValueError:
        raise ValueError("checkout_id must be a UUID string") from None


# Validate product IDs, positive quantities, and duplicate items.
def validateItems(items):
    if not isinstance(items, list) or not 1 <= len(items) <= 100:
        raise ValueError("items must contain between 1 and 100 products")
    
    result = []
    seen = set()

    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Each item must be an object")
        
        productId = item.get("product_id")
        quantity = item.get("quantity")

        # Between 1 and maximum signed 64-bit int
        if type(productId) is not int or not 1 <= productId <= 9223372036854775807:
            raise ValueError("product_id must be a positive integer")

        # Between 1 and maximum signed 32-bit int
        if type(quantity) is not int or not 1 <= quantity <= 2147483647:
            raise ValueError("quantity must be a positive integer")
        
        if productId in seen:
            raise ValueError("Combine duplicate product quantities before reserving")
        seen.add(productId)

        # Ignore client-supplied prices and names, the repository reads the authoritative 
        # values from the SQLite database
        result.append({"product_id": productId, "quantity": quantity})

    return sorted(result, key=lambda item: item["product_id"])


# Create Reservation class object from reservation record
def _toReservation(record):
    return Reservation(
        checkoutId=record["checkout_id"], status=record["status"],
        expiresAt=record["expires_at"],
        items=[ReservationItem(
            productId=item["product_id"], quantity=item["quantity"],
            productName=item["product_name"], unitPriceCents=item["unit_price_cents"],
        ) for item in record["items"]],
    )


# Validate input and create or retrieve a matching reservation.
def reserveInventory(checkoutId, items):
    return _toReservation(
        repo.reserve(
            validateCheckoutId(checkoutId),
            validateItems(items)
        )
    )


# Validate the identifier and retrieve the reservation.
def getReservation(checkoutId): 
    return _toReservation(
        repo.getById(
            validateCheckoutId(checkoutId)
        )
    )


# Commit a held reservation or reject an incompatible state.
def commitReservation(checkoutId):
    return _toReservation(
        repo.changeStatus(
            validateCheckoutId(checkoutId), "commit"
        )
    )


# Release held stock while preventing release of committed stock.
def releaseReservation(checkoutId):
    return _toReservation(
        repo.changeStatus(
            validateCheckoutId(checkoutId),
            "release"
        )
    )