from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

class PortalException(Exception):
    def __init__(self, code: str, message: str, status_code: int = status.HTTP_400_BAD_REQUEST):
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(message)

def setup_exception_handlers(app: FastAPI):
    @app.exception_handler(PortalException)
    async def portal_exception_handler(request: Request, exc: PortalException):
        from core.i18n import translate
        lang = request.headers.get("accept-language", "en")
        lang_code = lang.split(",")[0].split("-")[0].strip()
        
        translated_msg = translate(exc.code, lang=lang_code)
        if translated_msg == exc.code:
            translated_msg = exc.message

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "error": {
                    "code": exc.code,
                    "message": translated_msg
                }
            }
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        # Maps standard HTTPExceptions (like 404 Not Found) to the same error format
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "error": {
                    "code": exc.headers.get("X-Error-Code", "HTTP_EXCEPTION") if exc.headers else "HTTP_EXCEPTION",
                    "message": exc.detail
                }
            }
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        # Maps Pydantic validation errors
        errors = exc.errors()
        message = "Validation error: " + "; ".join([f"{'.'.join(str(loc) for loc in err['loc'])}: {err['msg']}" for err in errors])
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "success": False,
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": message
                }
            }
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        # Fallback handler for unhandled errors
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "error": {
                    "code": "INTERNAL_SERVER_ERROR",
                    "message": str(exc) if settings_allow_detail() else "An unexpected error occurred."
                }
            }
        )

def settings_allow_detail() -> bool:
    from core.config import settings
    return settings.APP_ENV != "production"
