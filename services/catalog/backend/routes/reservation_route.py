# File: reservation_route.py
# Description: Authentication, error, and operation routes
#              for the reservation/Saga system
# Author: Prashant Tawde

import hmac
import os
import sqlite3
from flask import Blueprint, jsonify, request
from backend.services import reservation_service as service
from backend.errors import (
    ProductNotFoundError,
    ReservationNotFoundError,
    ReservationConflictError,
    InsufficientStockError,
)

reservations_bp = Blueprint("reservations", __name__, url_prefix="/api/reservations")

# 
@reservations_bp.before_request
def authenticateService():
    # Get API token from env file
    token = os.environ.get("INTERNAL_API_TOKEN", "")

    if not token:
        return jsonify({"error": "API authentication is not configured"}), 503
    
    authorization = request.headers.get("Authorization", "")

    # Compare the supplied bearer token
    if not hmac.compare_digest(authorization.encode(), f"Bearer {token}".encode()):
        return jsonify({"error": "Unauthorized"}), 401


# Map errors to their respective standard HTTP errors:
# 400 = invalid input, 404 = not found, 409 = confict error,
# 503 = server unable to handle request

@reservations_bp.errorhandler(ValueError)
def invalidInput(error):
    return jsonify({"error": str(error)}), 400


@reservations_bp.errorhandler(ProductNotFoundError)
@reservations_bp.errorhandler(ReservationNotFoundError)
def notFound(error):
    return jsonify({"error": str(error)}), 404


@reservations_bp.errorhandler(ReservationConflictError)
@reservations_bp.errorhandler(InsufficientStockError)
def conflict(error):
    return jsonify({"error": str(error)}), 409


@reservations_bp.errorhandler(sqlite3.OperationalError)
def databaseError(error):

    if "locked" in str(error).lower() or "busy" in str(error).lower():
        response = jsonify({"error": "Inventory is busy or locked."})
        response.status_code = 503
        response.headers["Retry-After"] = "1"
        return response
    
    raise error


@reservations_bp.post("")
def reserve():

    """
    Reserve inventory for the supplied checkout ID and items
    
    Route: POST /api/reservations
    Returns:
        - 200: JSON object with the reservation's record
    """

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object")
    
    reservation = service.reserveInventory(data.get("checkout_id"), data.get("items"))
    return jsonify(reservation.getDict())


@reservations_bp.get("/<checkout_id>")
def getReservation(checkout_id):

    """
    Get a reservation's details by checkout id
    
    Route: GET /api/reservations/<checkout_id>
    Args: checkout_id
    Returns:
        - 200: JSON object with the reservation's record
    """

    return jsonify(service.getReservation(checkout_id).getDict())


@reservations_bp.post("/<checkout_id>/commit")
def commit(checkout_id):

    """
    Commit a checkout id's reservation to an order
    
    Route: POST /api/reservations/<checkout_id>/commit
    Args: checkout_id
    Returns:
        - 200: JSON object with the reservation's record
    """

    return jsonify(service.commitReservation(checkout_id).getDict())


@reservations_bp.post("/<checkout_id>/release")
def release(checkout_id):

    """
    Release the items from a checkout id's reservation 
    
    Route: POST /api/reservations/<checkout_id>/release
    Args: checkout_id
    Returns:
        - 200: JSON object with the reservation's record
    """

    return jsonify(service.releaseReservation(checkout_id).getDict())
