# File: app.py
# Description: Flask application file 
# Author: Prashant Tawde

import os

from flask import Flask

from backend.routes.auth_route import auth_bp
from backend.security.csrf import protectCsrf

app = Flask(__name__)

app.config.update(
    SESSION_COOKIE_SECURE=(
        os.getenv("SESSION_COOKIE_SECURE", "false").lower() == "true"
    ),
    CSRF_TRUSTED_ORIGINS={
        origin.strip()
        for origin in os.environ["CSRF_TRUSTED_ORIGINS"].split(",")
        if origin.strip()
    },
)

app.before_request(protectCsrf)
app.register_blueprint(auth_bp)