class AppError(Exception):
    def __init__(self, message: str = "Application error") -> None:
        super().__init__(message)
        self.message = message


class ConflictError(AppError):
    """409 — ресурс уже существует."""


class UnauthorizedError(AppError):
    """401 — не аутентифицирован / неверные креды / невалидный токен."""


class NotFoundError(AppError):
    """404 — ресурс не найден."""


class ValidationError(AppError):
    """422 — бизнес-валидация не прошла."""
