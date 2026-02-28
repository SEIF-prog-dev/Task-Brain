from fastapi import FastAPI, Request, HTTPException, status
from fastapi.responses import JSONResponse


# ── Custom Exception Classes ──────────────────────────────
class AppException(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail


class NotFoundError(AppException):
    def __init__(self, resource: str = "Resource"):
        super().__init__(404, f"{resource} not found")


class ForbiddenError(AppException):
    def __init__(self, message: str = "You don't have permission"):
        super().__init__(403, message)


class BadRequestError(AppException):
    def __init__(self, message: str = "Bad request"):
        super().__init__(400, message)


class ConflictError(AppException):
    def __init__(self, message: str = "Resource already exists"):
        super().__init__(409, message)


class UnauthorizedError(AppException):
    def __init__(self, message: str = "Not authenticated"):
        super().__init__(401, message)


# ── Register handlers on app ─────────────────────────────
def register_exception_handlers(app: FastAPI):

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail},
        )

    @app.exception_handler(ValueError)
    async def value_error_handler(request: Request, exc: ValueError):
        return JSONResponse(status_code=400, content={"detail": str(exc)})

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error", "type": type(exc).__name__},
        )
