import re

from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from api.errors import AppError, ErrorCode
from api.services.security import JwtService, PasswordManager
from api.v1.auth.schemas import TokenResponse, UserSignUpSchema
from db.models import User
from db.queries.user import UserQueryService


class SignUpService:
    password_manager = PasswordManager

    def __init__(self, session: AsyncSession, data: UserSignUpSchema):
        self.query = UserQueryService(session)
        self.data = data

    async def _is_email_exists(self) -> bool:
        return await self.query.is_email_exists(self.data.email)

    def validate_password(self) -> list[dict[str, str]]:
        errors: list[dict[str, str]] = []
        password = self.data.password
        if len(password) < 8:
            errors.append({"field": "password", "message": "Password must be at least 8 characters long"})
        if not re.search(r"[A-Z]", password):
            errors.append({"field": "password", "message": "Password must contain at least one uppercase letter"})
        if not re.search(r"[a-z]", password):
            errors.append({"field": "password", "message": "Password must contain at least one lowercase letter"})
        if not re.search(r"[0-9]", password):
            errors.append({"field": "password", "message": "Password must contain at least one digit"})
        if not re.search(r"[^a-zA-Z0-9]", password):
            errors.append({"field": "password", "message": "Password must contain at least one special character"})
        if self.data.password != self.data.password_confirm:
            errors.append({"field": "password_confirm", "message": "Passwords do not match"})
        return errors

    async def validate(self, raise_exception: bool = True) -> list[dict[str, str]]:
        if await self._is_email_exists():
            if raise_exception:
                raise AppError(ErrorCode.EMAIL_ALREADY_EXISTS)
            return [{"field": "email", "message": ErrorCode.EMAIL_ALREADY_EXISTS.message}]
        errors = self.validate_password()
        if errors and raise_exception:
            raise AppError(ErrorCode.INVALID_SIGNUP, fields=errors)
        return errors

    async def create_user(self) -> User:
        self.data.password = await run_in_threadpool(
            self.password_manager().get_hashed_password,
            self.data.password,
        )
        user = User(**self.data.model_dump(), is_active=True)
        try:
            await self.query.create_user(user)
        except IntegrityError as exc:
            await self.query.session.rollback()
            raise AppError(ErrorCode.EMAIL_ALREADY_EXISTS) from exc
        return user


class LoginService:
    password_manager = PasswordManager
    # Perform comparable password-hashing work when the account does not exist.
    dummy_password_hash = PasswordManager().get_hashed_password("timing-only-dummy-password")

    def __init__(self, session: AsyncSession, data: OAuth2PasswordRequestForm):
        self.data = data
        self.query = UserQueryService(session)

    async def authenticate(self) -> User:
        user = await self.query.get_user_by_email(self.data.username)
        manager = self.password_manager()
        if not user:
            await run_in_threadpool(manager.verify_password, self.data.password, self.dummy_password_hash)
            raise AppError(ErrorCode.WRONG_CREDENTIALS)
        if not await run_in_threadpool(manager.verify_password, self.data.password, user.password):
            raise AppError(ErrorCode.WRONG_CREDENTIALS)
        if not user.is_active:
            raise AppError(ErrorCode.NOT_ACTIVE)
        return user

    async def generate_response(self, user: User) -> TokenResponse:
        service = JwtService()
        access_token = service.create_access_token(user.id)
        refresh_token = service.create_refresh_token(user.id)
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
        )
