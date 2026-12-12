from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import OAuth2PasswordRequestForm
from jose import JWTError
from pydantic import ValidationError

from api.errors import AppException, ErrorCode
from api.services.dependencies.session import SessionDep
from api.services.rate_limit import enforce_auth_rate_limit
from api.services.security import JwtService
from db.queries.user import UserQueryService

from .schemas import RefreshTokenRequest, SignUpResponse, TokenResponse, UserSignUpSchema
from .services import LoginService, SignUpService


async def sign_up_view(data: UserSignUpSchema, session: SessionDep, request: Request) -> SignUpResponse:
    enforce_auth_rate_limit(request, "sign-up", limit=10)
    service = SignUpService(session, data)
    await service.validate()
    user = await service.create_user()
    return SignUpResponse(id=user.id)


async def sign_in_view(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()], session: SessionDep, request: Request
) -> TokenResponse:
    enforce_auth_rate_limit(request, "sign-in", limit=5)
    service = LoginService(session, form_data)
    user = await service.authenticate()
    return await service.generate_response(user)


async def refresh_view(data: RefreshTokenRequest, session: SessionDep, request: Request) -> TokenResponse:
    enforce_auth_rate_limit(request, "refresh", limit=10)
    service = JwtService()
    try:
        payload = service.decode_refresh_token(data.refresh_token)
    except (JWTError, ValidationError):
        raise AppException(ErrorCode.TOKEN_INVALID)
    user = await UserQueryService(session).get_user_by_id(payload.sub)
    if not user or not user.is_active:
        raise AppException(ErrorCode.TOKEN_INVALID)
    return TokenResponse(
        access_token=service.create_access_token(payload.sub),
        refresh_token=service.create_refresh_token(payload.sub),
    )
