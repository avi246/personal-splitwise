from flask import Flask

from repositories.group_repository import GroupRepository
from repositories.user_repository import UserRepository

from services.group_service import GroupService
from services.user_service import UserService

from routes.group_routes import (
    group_routes,
    register_routes as register_group_routes
)

from routes.auth_routes import (
    auth_routes,
    register_routes as register_auth_routes
)

from flask_login import LoginManager


app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-secret-key"

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "auth.login"  # Set the login view for unauthorized access
# Create repositories
group_repository = GroupRepository()
user_repository = UserRepository()

@login_manager.user_loader
def load_user(user_id):
    return user_repository.get_user_by_id(int(user_id))

# Create services and inject repositories
group_service = GroupService(group_repository)
user_service = UserService(user_repository)


# Inject services into routes
register_group_routes(group_service, user_service)
register_auth_routes(user_service)


# Register blueprints with Flask
app.register_blueprint(group_routes)
app.register_blueprint(auth_routes)


if __name__ == "__main__":
    app.run(debug=True)