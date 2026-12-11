from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from api.errors.exceptions import AppException


async def app_exception_handler(request: Request, exc: Exception) -> Response:
    if not isinstance(exc, AppException):
        raise exc
    headers = {
        "WWW-Authenticate": "Bearer"
    } if exc.status_code == 401 else None
    return JSONResponse(status_code=exc.status_code, content=exc.to_dict(), headers=headers)
