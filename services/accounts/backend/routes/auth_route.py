# File: auth_route.py
# Description: Expose Auth API Endpoints and route them to
#              the proccessing layer
# Author: Prashant Tawde

from flask import Blueprint, current_app, jsonify, request, make_response

from backend.services import auth_service as auth
from backend.services import session_service

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

SESSION_COOKIE_NAME = "sessionId"
SESSION_TTL = 60 * 60 * 24


@auth_bp.post("/login")
def login():
    # Validate credentials and create a Redis-backed session.
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Expected a JSON object."}), 400

    user = auth.login(
        data.get("email"),
        data.get("password"),
    )

    if user is None:
        return jsonify({"error": "Invalid email or password."}), 401

    session_service.deleteSession(
        request.cookies.get(SESSION_COOKIE_NAME)
    )

    userSession = session_service.createSession(user)

    response = make_response(jsonify({
        "message": "Login successful",
        "user": {
            "user_id": user.getId(), "email": user.getEmail()
        }
    }), 200)

    response.set_cookie(
        SESSION_COOKIE_NAME,
        userSession.getId(),
        httponly=True,
        secure=current_app.config.get("SESSION_COOKIE_SECURE", False),
        samesite="Lax",
        max_age=SESSION_TTL,
        path="/",
    )

    return response


@auth_bp.post("/register")
def register():
    # Validate registration data and create an account.
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Expected a JSON object."}), 400

    try:
        registered = auth.register(
            data.get("email"),
            data.get("firstName"),
            data.get("lastName"),
            data.get("password"),
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    if not registered:
        return jsonify({
            "error": "There was an error while creating your account."
        }), 400

    return jsonify({
        "message": "Account created successfully."
    }), 201


@auth_bp.post("/logout")
def logout():
    # Delete the Redis session and clear its browser cookie.
    session_service.deleteSession(
        request.cookies.get(SESSION_COOKIE_NAME)
    )

    response = make_response(jsonify({
        "message": "Logout successful."
    }), 200)

    response.delete_cookie(
        SESSION_COOKIE_NAME,
        path="/",
        secure=current_app.config.get("SESSION_COOKIE_SECURE", False),
        httponly=True,
        samesite="Lax",
    )

    return response


@auth_bp.get("/me")
def current_user():
    # Return the identity associated with a valid session.
    userSession = session_service.getSession(
        request.cookies.get(SESSION_COOKIE_NAME)
    )

    if userSession is None:
        user = None
    else: 
        user = auth.getUserById(userSession.getUserId())

    if user is None:
        userData = None
    else: 
        userData = {
            "user_id": user.getId(),
            "email": user.getEmail(),
            "firstName": user.getName()[0],
            "isAdmin": bool(user.checkAdmin()),
        }

    response = make_response(jsonify({
        "user": userData
    }), 200)

    response.headers["Cache-Control"] = "no-store"

    return response