class SearchPlatformError(Exception):
    """Base error."""
class ValidationError(SearchPlatformError):
    pass
class NotFoundError(SearchPlatformError):
    pass
class DuplicateError(SearchPlatformError):
    pass
class InventoryError(SearchPlatformError):
    pass
class QueryError(SearchPlatformError):
    pass
