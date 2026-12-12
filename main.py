import logging

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware

from api.errors import (
    AppException,
    app_exception_handler,
    http_exception_handler,
    request_validation_exception_handler,
    unhandled_exception_handler,
)
from api.v1.routers import router as v1_router
from core import lifespan, settings

logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)


def get_application() -> FastAPI:
    swagger_enabled = settings.DEBUG or settings.swagger.enabled
    application = FastAPI(
        title=settings.project_name,
        docs_url=settings.swagger.docs_url if swagger_enabled else None,
        redoc_url=settings.swagger.redoc_url if swagger_enabled else None,
        openapi_url=settings.swagger.openapi_url if swagger_enabled else None,
        swagger_ui_parameters=settings.swagger.ui_parameters,
        generate_unique_id_function=lambda route: f"{route.tags[0]}-{route.name}",
        lifespan=lifespan,
        middleware=[
            Middleware(
                CORSMiddleware,
                allow_origins=settings.cors.allow_origins,
                allow_credentials=settings.cors.allow_credentials,
                allow_methods=settings.cors.allow_methods,
                allow_headers=settings.cors.allow_headers,
            )
        ],
    )
    application.include_router(v1_router, prefix='/api/v1')
    application.add_exception_handler(AppException, app_exception_handler)
    application.add_exception_handler(StarletteHTTPException, http_exception_handler)
    application.add_exception_handler(RequestValidationError, request_validation_exception_handler)
    application.add_exception_handler(Exception, unhandled_exception_handler)
    return application


app = get_application()


if __name__ == '__main__' and settings.DEBUG:
    from dotenv import load_dotenv
    from uvicorn import run

    load_dotenv()

    run('main:app', host='0.0.0.0', port=8080, reload=True)
