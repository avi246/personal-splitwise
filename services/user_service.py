from werkzeug.security import generate_password_hash, check_password_hash
from exceptions.user_exceptions import (UserAlreadyExistsError, InvalidCredentialsError)

class UserService:

    def __init__(self, user_repository):
        self.user_repository = user_repository

    def register_user(self, name, email, password):
        email = email.strip().lower()
        # existing_user = self.user_repository.get_user_by_email(email)

        # if existing_user is not None:
        #     raise UserAlreadyExistsError("A user with this email already exists")  # User already exists

        password_hash = generate_password_hash(password)
        return self.user_repository.create_user(name, email, password_hash)

    def authenticate_user(self, email, password):
        # Normalize the email in the same way as during signup.
        email = email.strip().lower()

        # Retrieve the user associated with this email.
        user = self.user_repository.get_user_by_email(email)

        # Authentication fails if the email does not exist
        # or the submitted password does not match the stored hash.
        if user is None or not check_password_hash(
            user.password_hash,
            password
        ):
            raise InvalidCredentialsError("Invalid email or password")

        # Credentials are valid, so return the authenticated User object.
        return user

    def get_user_by_email(self, email):
        return self.user_repository.get_user_by_email(email)
