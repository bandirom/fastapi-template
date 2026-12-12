import logging

from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from api.errors.codes import ErrorCode
from api.errors.exceptions import AppException

logger = logging.getLogger(__name__)


def _error_response(
    error_code: ErrorCode,
    *,
    fields: list[dict[str, str]] | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    body = {
        "error": {
            "code": error_code.code,
            "message": error_code.message,
            "fields": fields,
        }
    }
    response_headers = dict(headers or {})
    if error_code.status_code == 401:
        response_headers.setdefault("WWW-Authenticate", "Bearer")
    return JSONResponse(status_code=error_code.status_code, content=body, headers=response_headers)


async def app_exception_handler(request: Request, exc: Exception) -> Response:
    if not isinstance(exc, AppException):
        raise exc
    return _error_response(exc.error_code, fields=exc.fields)


async def http_exception_handler(request: Request, exc: Exception) -> Response:
    if not isinstance(exc, StarletteHTTPException):
        raise exc
    error_code = ErrorCode.for_http_status(exc.status_code)
    return _error_response(error_code, headers=exc.headers)


async def request_validation_exception_handler(request: Request, exc: Exception) -> Response:
    if not isinstance(exc, RequestValidationError):
        raise exc
    fields = [
        {
            "field": ".".join(str(part) for part in error["loc"]),
            "message": error["msg"],
        }
        for error in exc.errors()
    ]
    return _error_response(ErrorCode.REQUEST_VALIDATION, fields=fields)


async def unhandled_exception_handler(request: Request, exc: Exception) -> Response:
    logger.error(
        "Unhandled request exception for %s %s",
        request.method,
        request.url.path,
        exc_info=(type(exc), exc, exc.__traceback__),
    )
    return _error_response(ErrorCode.INTERNAL_ERROR)
