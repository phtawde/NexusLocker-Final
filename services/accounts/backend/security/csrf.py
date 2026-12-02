# File: csrf.py
# Description: Prevent CSRF attacks by only allowing browser
#              requests from trusted sites
# Author: Prashant Tawde

from urllib.parse import urlsplit

from flask import current_app, jsonify, request


SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}


def getRequestOrigin():
    # Read Origin, falling back to the origin portion of Referer.
    origin = request.headers.get("Origin")

    if origin is not None:
        return origin

    referer = request.headers.get("Referer")

    if not referer:
        return None

    try:
        parsed = urlsplit(referer)

        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            return None

        return f"{parsed.scheme}://{parsed.netloc}"
    except ValueError:
        return None


def protectCsrf():
    # Reject state-changing browser requests from untrusted origins.
    if request.method in SAFE_METHODS:
        return None

    origin = getRequestOrigin()
    allowedOrigins = current_app.config["CSRF_TRUSTED_ORIGINS"]

    if origin is None or origin == "null" or origin not in allowedOrigins:
        return jsonify({
            "error": "Request origin is not allowed."
        }), 403

    return None