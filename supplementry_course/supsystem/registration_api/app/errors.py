class RuleError(Exception):
    """A business rule or security rule was broken. The API turns it into an HTTP error."""

    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message
