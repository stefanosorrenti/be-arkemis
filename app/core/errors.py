class AppError(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        details: list[dict] | None = None,
    ):
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details if details is not None else []
