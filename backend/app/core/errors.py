"""Typed application errors and the standard API error envelope."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class UnearthError(Exception):
    code: str = "INTERNAL_ERROR"
    status_code: int = 400

    def __init__(self, message: str, details: object = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details


class ValidationError(UnearthError):
    code = "VALIDATION_ERROR"
    status_code = 422


class NotFoundError(UnearthError):
    code = "NOT_FOUND"
    status_code = 404


class ConflictError(UnearthError):
    code = "CONFLICT"
    status_code = 409


class AuthRequiredError(UnearthError):
    code = "AUTH_REQUIRED"
    status_code = 401


class PermissionDeniedError(UnearthError):
    code = "PERMISSION_DENIED"
    status_code = 403


class SourceUnreachableError(UnearthError):
    code = "SOURCE_UNREACHABLE"
    status_code = 502


class UnsafeSQLError(UnearthError):
    code = "UNSAFE_SQL_REJECTED"
    status_code = 400


class FileRejectedError(UnearthError):
    code = "FILE_REJECTED"
    status_code = 400


class ToolUnsafeError(UnearthError):
    code = "TOOL_UNSAFE"
    status_code = 409


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(UnearthError)
    async def handle_unearth_error(_request: Request, exc: UnearthError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": exc.code, "message": exc.message, "details": exc.details}},
        )
