from backend.repositories import reservation_repo as repo
from backend.errors import ReservationConflictError


def validateCheckoutId(checkoutId):
    # Validate and normalize the checkout identifier.
    raise NotImplementedError


def validateItems(items):
    # Validate product IDs, positive quantities, and duplicate items.
    raise NotImplementedError


def reserveInventory(checkoutId, items):
    # Validate input and create or retrieve a matching reservation.
    raise NotImplementedError


def getReservation(checkoutId):
    # Validate the identifier and retrieve the reservation.
    raise NotImplementedError


def commitReservation(checkoutId):
    # Commit a held reservation or reject an incompatible state.
    raise NotImplementedError


def releaseReservation(checkoutId):
    # Release held stock while preventing release of committed stock.
    raise NotImplementedError