# File: app.py
# Description: Configure the Orders Flask application and register its routes.
# Author: NexusLocker project team (individual author unlisted)

# Configure shared authentication, origin protection and API errors.
import os
import sqlite3
from urllib.parse import urlsplit

from flask import Flask, g, jsonify, request
from werkzeug.exceptions import HTTPException
from backend.clients.accounts_client import getCurrentUser
from backend.errors import (
    AccountsUnavailableError, CatalogUnavailableError, CatalogRequestError,
    ProductNotFoundError, OrderNotFoundError,
)
from backend.routes.checkout_route import checkout_bp
from backend.routes.order_route import orders_bp

app = Flask(__name__)
app.config["CSRF_TRUSTED_ORIGINS"] = {
    origin.strip()
    for origin in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",")
    if origin.strip()
}


@app.before_request
def authenticateUser():
    if request.blueprint not in {"checkout", "orders"} or request.method == "OPTIONS":
        return None

    if request.method not in {"GET", "HEAD"}:
        origin = request.headers.get("Origin")
        if origin is None:
            try:
                referer = urlsplit(request.headers.get("Referer", ""))
                origin = f"{referer.scheme}://{referer.netloc}"
            except ValueError:
                origin = None
        if not origin or origin not in app.config["CSRF_TRUSTED_ORIGINS"]:
            return jsonify({"error": "Request origin is not allowed"}), 403

    user = getCurrentUser(request.cookies.get("sessionId"))
    if user is None:
        return jsonify({"error": "Sign in required"}), 401
    g.user = user


@app.after_request
def preventPrivateCaching(response):
    if request.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.errorhandler(ValueError)
def invalid_input(error):
    return jsonify({"error": str(error)}), 400


@app.errorhandler(ProductNotFoundError)
def missing_cart_product(error):
    return jsonify({"error": str(error)}), 404


@app.errorhandler(OrderNotFoundError)
def missing_order(error):
    return jsonify({"error": "Order not found"}), 404


@app.errorhandler(AccountsUnavailableError)
@app.errorhandler(CatalogUnavailableError)
def unavailable_service(error):
    return jsonify({"error": "A required service is unavailable. Retry shortly."}), 503


@app.errorhandler(CatalogRequestError)
def catalog_rejected(error):
    if error.statusCode in {400, 404, 409}:
        return jsonify({"error": str(error)}), error.statusCode
    return jsonify({"error": "Catalog rejected the internal request"}), 502


@app.errorhandler(sqlite3.OperationalError)
def database_busy(error):
    if "locked" in str(error).lower() or "busy" in str(error).lower():
        response = jsonify({"error": "Database is busy. Retry shortly."})
        response.headers["Retry-After"] = "1"
        return response, 503
    raise error


@app.errorhandler(sqlite3.IntegrityError)
def data_conflict(error):
    return jsonify({"error": "The request conflicts with existing data"}), 409


@app.errorhandler(HTTPException)
def http_error(error):
    return jsonify({"error": error.description}), error.code


app.register_blueprint(checkout_bp)
app.register_blueprint(orders_bp)
