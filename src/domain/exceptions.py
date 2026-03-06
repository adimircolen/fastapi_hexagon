class DomainError(Exception):
    pass


class InvalidOperationError(DomainError):
    pass


class NotFoundError(DomainError):
    pass
