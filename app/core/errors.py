from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class DomainError(Exception):
    status_code = 400
    code = "domain_error"

    def __init__(self, message: str = ""):
        super().__init__(message or self.code)


class AuthenticationError(DomainError):
    status_code, code = 401, "authentication_failed"


class PermissionDenied(DomainError):
    status_code, code = 403, "permission_denied"


class NotFound(DomainError):
    # Also used when a resource exists in ANOTHER tenant, so existence is never revealed.
    status_code, code = 404, "not_found"


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(DomainError)
    async def _handle(_: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse({"error": exc.code}, status_code=exc.status_code)
