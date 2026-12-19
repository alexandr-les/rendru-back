from typing import Any

from fastapi.responses import JSONResponse


class ErrorResponse(JSONResponse):
    def __init__(self, status_code: int, code: str, message: str) -> None:
        super().__init__(
            status_code=status_code,
            content={"error": {"code": code, "message": message}},
        )


class BadRequestResponse(ErrorResponse):
    def __init__(self, message: str = "Bad request") -> None:
        super().__init__(400, "bad_request", message)


class UnauthorizedResponse(ErrorResponse):
    def __init__(self, message: str = "Unauthorized") -> None:
        super().__init__(401, "unauthorized", message)


class ForbiddenResponse(ErrorResponse):
    def __init__(self, message: str = "Forbidden") -> None:
        super().__init__(403, "forbidden", message)


class NotFoundResponse(ErrorResponse):
    def __init__(self, message: str = "Not found") -> None:
        super().__init__(404, "not_found", message)


class ConflictResponse(ErrorResponse):
    def __init__(self, message: str = "Conflict") -> None:
        super().__init__(409, "conflict", message)


class UnprocessableResponse(ErrorResponse):
    def __init__(self, message: str = "Unprocessable entity") -> None:
        super().__init__(422, "unprocessable_entity", message)


class InternalErrorResponse(ErrorResponse):
    def __init__(self, message: str = "Internal server error") -> None:
        super().__init__(500, "internal_error", message)
