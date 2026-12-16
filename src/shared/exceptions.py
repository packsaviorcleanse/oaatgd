# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
class ApplicationError(Exception):
    code: str = "unexpected_error"
    status: int = 500

    def __init__(self, message: str, code: str | None = None, status: int | None = None):
        self.message = message
        if code is not None:
            self.code = code
        if status is not None:
            self.status = status
        super().__init__(message)


class DomainError(ApplicationError):
    pass

class InfrastructureError(ApplicationError):
    pass
