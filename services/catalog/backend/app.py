# File: app.py
# Description: Configure the Catalog Flask application and register its routes.
# Author: NexusLocker project team (individual author unlisted)

from flask import Flask
from backend.routes.products_route import products_bp
from backend.routes.reservation_route import reservations_bp

app = Flask(__name__)

app.register_blueprint(products_bp)
app.register_blueprint(reservations_bp)