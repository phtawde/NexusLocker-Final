class AccountsUnavailableError(RuntimeError):
    pass

class CatalogUnavailableError(RuntimeError):
    pass

class CatalogRequestError(RuntimeError):
    def __init__(self, message, statusCode):
        super().__init__(message)
        self.statusCode = statusCode