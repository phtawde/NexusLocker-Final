import os
from flask import Flask

from backend.routes.auth_route import auth_bp

app = Flask(__name__)

app.config.update(
    SECRET_KEY=os.environ["FLASK_SECRET_KEY"],
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=False,  # Local HTTP development
    SESSION_COOKIE_SAMESITE="Lax",
)

app.register_blueprint(auth_bp)