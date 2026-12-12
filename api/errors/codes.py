from enum import Enum


class ErrorCode(Enum):
    """Stable API error identifiers with their canonical HTTP status and message."""

    WRONG_CREDENTIALS = ("auth.invalid_credentials", 401, "Email or password is incorrect")
    AUTHENTICATION_REQUIRED = ("auth.required", 401, "Authentication is required")
    TOKEN_EXPIRED = ("auth.token_expired", 401, "Token expired")
    TOKEN_INVALID = ("auth.token_invalid", 401, "Could not validate credentials")
    NOT_ACTIVE = ("auth.account_inactive", 403, "Account is not active")
    FORBIDDEN = ("request.forbidden", 403, "The request is not permitted")
    USER_NOT_FOUND = ("users.not_found", 404, "User not found")
    ROUTE_NOT_FOUND = ("request.not_found", 404, "Resource not found")
    METHOD_NOT_ALLOWED = ("request.method_not_allowed", 405, "Method not allowed")
    EMAIL_ALREADY_EXISTS = ("users.email_already_exists", 409, "Email is already registered")
    CONFLICT = ("request.conflict", 409, "The request conflicts with the current resource state")
    BAD_REQUEST = ("request.bad_request", 400, "Invalid request")
    INVALID_SIGNUP = ("users.invalid_signup", 422, "Signup data is invalid")
    UNSUPPORTED_MEDIA_TYPE = ("request.unsupported_media_type", 415, "Unsupported media type")
    PAYLOAD_TOO_LARGE = ("request.payload_too_large", 413, "Request body is too large")
    REQUEST_VALIDATION = ("validation.invalid_request", 422, "Request validation failed")
    RATE_LIMITED = ("request.rate_limited", 429, "Too many requests")
    INTERNAL_ERROR = ("server.internal_error", 500, "An unexpected error occurred")
    BAD_GATEWAY = ("server.bad_gateway", 502, "A dependent service failed")
    SERVICE_UNAVAILABLE = ("server.unavailable", 503, "Service is temporarily unavailable")

    def __init__(self, code: str, status_code: int, message: str):
        self.code = code
        self.status_code = status_code
        self.message = message

    @classmethod
    def for_http_status(cls, status_code: int) -> "ErrorCode":
        return {
            400: cls.BAD_REQUEST,
            401: cls.AUTHENTICATION_REQUIRED,
            403: cls.FORBIDDEN,
            404: cls.ROUTE_NOT_FOUND,
            405: cls.METHOD_NOT_ALLOWED,
            409: cls.CONFLICT,
            413: cls.PAYLOAD_TOO_LARGE,
            415: cls.UNSUPPORTED_MEDIA_TYPE,
            422: cls.REQUEST_VALIDATION,
            429: cls.RATE_LIMITED,
            500: cls.INTERNAL_ERROR,
            502: cls.BAD_GATEWAY,
            503: cls.SERVICE_UNAVAILABLE,
        }.get(status_code, cls.INTERNAL_ERROR)
