# File: product_route.py
# Description: Product API routes exposing the service layer to
#              REST calls
# Author: NexusLocker project team (individual author unlisted)

import os
import sqlite3
from urllib.parse import urlsplit

import requests
from flask import Blueprint, jsonify, request
from backend.errors import ProductNotFoundError

from backend.services.product_service import (
    getLatestProducts,
    getAllProducts,
    getProductById,
    getProductBySlug,
    searchCatalog,
    addProduct,
    updateProduct,
    deleteProduct,
)

products_bp = Blueprint("products", __name__, url_prefix="/api/products")


@products_bp.get("/featured")
def featured_products():

    # Return 4 most recently added products
    # Route: GET /api/products/featured
    # Response: 200: JSON array

    product_list = getLatestProducts(4)
    products = [product.getDict() for product in product_list]

    return jsonify(products)


@products_bp.get("/search")
def search_products():

    # Search products for specific query
    # Route: GET /api/products/search?q=<query>
    # Response: 200: JSON array; Empty array when no match found

    query = request.args.get("q", "").strip()

    return jsonify(searchCatalog(query))


@products_bp.get("/<int:product_id>")
def product_by_id(product_id):

    # Get a product's details by its ID
    # Route: GET /api/products/<int:product_id>
    # Args: product_id
    # Response: 200: JSON object of product details
    #           404: JSON error object if non-existent

    try:
        product = getProductById(product_id)
    except ProductNotFoundError:
        return jsonify({"error": "Product not found"}), 404

    return jsonify(product.getDict())


@products_bp.get("/<string:catalog_key>")
def product_by_slug(catalog_key):

    # Get product by catalog key A.K.A the url slug

    product = getProductBySlug(catalog_key)

    if product is None:
        return jsonify({"error": "Product not found"}), 404

    return jsonify(product.getDict())


@products_bp.get("")
def all_products():

    # Get all products
    # Route: GET /api/products
    # Response: 200: JSON array; Empty array when no products found

    product_list = getAllProducts()
    product_info = [product.getDict() for product in product_list]

    return jsonify(product_info)

# Only administrators may change inventory. The accounts service verifies
# the browser session; a flag supplied by the browser is never trusted.
@products_bp.before_request
def authenticateAdmin():
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return None

    allowedOrigins = {
        origin.strip()
        for origin in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",")
        if origin.strip()
    }
    origin = request.headers.get("Origin")
    if origin is None:
        referer = urlsplit(request.headers.get("Referer", ""))
        origin = f"{referer.scheme}://{referer.netloc}"
    if origin not in allowedOrigins:
        return jsonify({"error": "Request origin is not allowed"}), 403

    sessionId = request.cookies.get("sessionId")
    if not sessionId:
        return jsonify({"error": "Sign in required"}), 401

    try:
        response = requests.get(
            f"{os.environ['ACCOUNTS_URL'].rstrip('/')}/api/auth/me",
            cookies={"sessionId": sessionId},
            timeout=(3, 10),
            allow_redirects=False,
        )
        if response.status_code != 200:
            return jsonify({"error": "Accounts service is unavailable"}), 503
        data = response.json()
        if not isinstance(data, dict) or "user" not in data:
            return jsonify({"error": "Invalid accounts response"}), 503
        user = data["user"]
    except (requests.RequestException, ValueError):
        return jsonify({"error": "Accounts service is unavailable"}), 503

    if user is None:
        return jsonify({"error": "Sign in required"}), 401
    if not isinstance(user, dict) or user.get("isAdmin") is not True:
        return jsonify({"error": "Administrator access required"}), 403


@products_bp.errorhandler(ValueError)
def invalid_product(error):
    return jsonify({"error": str(error)}), 400


@products_bp.errorhandler(ProductNotFoundError)
def missing_product(error):
    return jsonify({"error": "Product not found"}), 404


@products_bp.errorhandler(sqlite3.IntegrityError)
def product_conflict(error):
    return jsonify({
        "error": "Product conflicts with an existing record or reservation history"
    }), 409


# Read the form's basic inventory fields.
def _productFields():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object")
    return (
        data.get("name"), data.get("description", ""),
        data.get("category"), data.get("price"), data.get("stock"),
    )


@products_bp.post("")
def create_product():
    product = addProduct(*_productFields())
    return jsonify(product.getDict()), 201


@products_bp.put("/<int:product_id>")
def update_product(product_id):
    product = updateProduct(product_id, *_productFields())
    return jsonify(product.getDict())


@products_bp.delete("/<int:product_id>")
def delete_product(product_id):
    deleteProduct(product_id)
    return jsonify({"message": "Product deleted successfully"})
