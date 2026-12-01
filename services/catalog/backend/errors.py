# File: errors.py
# Description: Define the Catalog service error module.
# Author: NexusLocker project team (individual author unlisted)

class ProductError(Exception):
    pass


class ProductNotFoundError(ProductError):
    pass


class InvalidSearchFieldError(ProductError):
    pass

class ReservationError(Exception):
    # Base exception for reservation failures.
    pass


class ReservationNotFoundError(ReservationError):
    # The requested reservation does not exist.
    pass


class ReservationConflictError(ReservationError):
    # The request conflicts with existing reservation data or state.
    pass


class InsufficientStockError(ReservationError):
    # A product does not have enough available inventory.
    pass