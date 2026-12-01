# File: errors.py
# Description: Define the Orders service error module.
# Author: NexusLocker project team (individual author unlisted)


class ProductError(Exception):
    pass

class ProductNotFoundError(ProductError):
    pass

class InvalidSearchFieldError(ProductError):
    pass

class OrderError(Exception):
    pass

class OrderNotFoundError(OrderError):
    pass

class AccountsUnavailableError(RuntimeError):
    pass

class CatalogUnavailableError(RuntimeError):
    pass

class CatalogRequestError(RuntimeError):
    def __init__(self, message, statusCode):
        super().__init__(message)
        self.statusCode = statusCode

