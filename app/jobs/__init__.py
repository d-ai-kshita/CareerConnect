from flask import Flask, redirect, url_for
from flask_wtf.csrf import CSRFProtect

from config import Config
from app.extensions import login_manager
from app.database import init_db

csrf = CSRFProtect()


def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    # Enable CSRF protection
    csrf.init_app(app)

    # Initialize login manager
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    # Register application blueprints
    from app.auth.routes import auth
    from app.jobs.routes import jobs
    from app.admin.routes import admin

    app.register_blueprint(auth, url_prefix="/auth")
    app.register_blueprint(jobs)
    app.register_blueprint(admin, url_prefix="/admin")

    # Initialize database
    with app.app_context():
        init_db(app)

    @app.route("/")
    def home():
        return redirect(url_for("jobs.index"))

    return app