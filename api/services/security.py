from datetime import datetime, timedelta, timezone
from typing import Any

from jose import jwt
from pydantic import BaseModel
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from pwdlib.hashers.bcrypt import BcryptHasher

from core import settings


class TokenPayload(BaseModel):
    sub: int
    exp: int


class JwtService:

    def __init__(
        self,
        access_token_expire_minutes: int = None,
        refresh_token_expire_minutes: int = None,
        algorithm: str = None,
    ):
        self.access_token_expire = access_token_expire_minutes or settings.jwt.ACCESS_TOKEN_EXPIRE_MINUTES
        self.refresh_token_expire = refresh_token_expire_minutes or settings.jwt.REFRESH_TOKEN_EXPIRE_MINUTES
        self.algorithm = algorithm or settings.jwt.ALGORITHM
        self.access_token_secret_key = settings.jwt.SECRET_KEY
        self.refresh_token_secret_key = settings.jwt.REFRESH_SECRET_KEY

    def get_tokens(self, user_id: int) -> dict:
        access_token = self.create_access_token(subject=user_id)
        refresh_token = self.create_refresh_token(subject=user_id)
        return {"access_token": access_token, "refresh_token": refresh_token}

    def create_access_token(self, subject: str | Any) -> str:
        return self.__get_encoded_jwt(subject, self.access_token_expire, self.access_token_secret_key)

    def create_refresh_token(self, subject: str | Any) -> str:
        return self.__get_encoded_jwt(subject, self.refresh_token_expire, self.refresh_token_secret_key)

    def __get_encoded_jwt(self, subject: str, expires_minutes: int, secret_key: str) -> str:
        expires_delta = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
        to_encode = {"exp": expires_delta, "sub": str(subject)}
        encoded_jwt = jwt.encode(
            claims=to_encode,
            key=secret_key,
            algorithm=self.algorithm,
        )
        return encoded_jwt

    def decode_token(self, token: str) -> TokenPayload:
        payload = jwt.decode(token, self.access_token_secret_key, algorithms=[self.algorithm])
        return TokenPayload.model_validate(payload)

    def decode_refresh_token(self, token: str) -> TokenPayload:
        payload = jwt.decode(token, self.refresh_token_secret_key, algorithms=[self.algorithm])
        return TokenPayload.model_validate(payload)


class PasswordManager:
    # First hasher is used for new hashes; bcrypt remains enabled only to
    # verify and transparently upgrade existing password hashes.
    password_context = PasswordHash(
        (
            Argon2Hasher(time_cost=2, memory_cost=19 * 1024, parallelism=1),
            BcryptHasher(),
        )
    )

    def get_hashed_password(self, password: str) -> str:
        return self.password_context.hash(password)

    def verify_password(self, password: str, hashed_pass: str) -> bool:
        return self.password_context.verify(password, hashed_pass)

    def verify_and_update(self, password: str, hashed_pass: str) -> tuple[bool, str | None]:
        return self.password_context.verify_and_update(password, hashed_pass)
