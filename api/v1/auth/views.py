from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordRequestForm
from jwt.exceptions import InvalidTokenError
from pydantic import ValidationError

from api.errors import AppException, ErrorCode
from api.services.dependencies.session import SessionDep
from api.services.security import JwtService
from db.queries.user import UserQueryService

from .schemas import RefreshTokenRequest, SignUpResponse, TokenResponse, UserSignUpSchema
from .services import LoginService, SignUpService


async def sign_up_view(data: UserSignUpSchema, session: SessionDep) -> SignUpResponse:
    service = SignUpService(session, data)
    await service.validate()
    user = await service.create_user()
    return SignUpResponse(id=user.id)


async def sign_in_view(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: SessionDep,
) -> TokenResponse:
    service = LoginService(session, form_data)
    user = await service.authenticate()
    return await service.generate_response(user)


async def refresh_view(data: RefreshTokenRequest, session: SessionDep) -> TokenResponse:
    service = JwtService()
    try:
        payload = service.decode_refresh_token(data.refresh_token)
    except (InvalidTokenError, ValidationError):
        raise AppException(ErrorCode.TOKEN_INVALID)
    user = await UserQueryService(session).get_user_by_id(payload.sub)
    if not user or not user.is_active:
        raise AppException(ErrorCode.TOKEN_INVALID)
    return TokenResponse(
        access_token=service.create_access_token(payload.sub),
        refresh_token=service.create_refresh_token(payload.sub),
    )
