from flask import Flask
from flask_login import LoginManager, UserMixin
from config.settings import Config
from . import models

login_manager = LoginManager()
login_manager.login_view = "auth.login"

class User(UserMixin):
    def __init__(self, username, role="admin"):
        self.id = username
        self.role = role

@login_manager.user_loader
def load_user(user_id):
    row = models.get_user(Config.DB_PATH, user_id)
    if row:
        return User(row["username"], row["role"])
    return None

def create_app():
    app = Flask(__name__, template_folder="../frontend/templates", static_folder="../frontend/static")
    app.config.from_object(Config)

    models.init_db(app.config["DB_PATH"])
    models.ensure_admin(app.config["DB_PATH"], Config.ADMIN_USER, Config.ADMIN_PASSWORD)

    login_manager.init_app(app)

    from .auth import bp as auth_bp
    from .views import bp as views_bp
    from .api import bp as api_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(views_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    return app
