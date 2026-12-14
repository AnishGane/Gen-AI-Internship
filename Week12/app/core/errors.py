class AppError(Exception):

    def __init__(self, message: str, status_code: int = 400, code: str = "app_error"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code


class LLMUnavailable(AppError):
    def __init__(self, message: str):
        super().__init__(message, status_code=503, code="llm_unavailable")
