from .codes import ErrorCode


class AppException(Exception):
    def __init__(self, error_code: ErrorCode, *, fields: list[dict[str, str]] | None = None):
        self.error_code = error_code
        self.fields = fields
        super().__init__(error_code.message)

    @property
    def status_code(self) -> int:
        return self.error_code.status_code
