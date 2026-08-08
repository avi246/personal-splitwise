class UserAlreadyExistsError(Exception):
    """Exception raised when a user already exists in the system."""
    pass

class InvalidCredentialsError(Exception):
    """Exception raised when the provided credentials are invalid."""
    pass