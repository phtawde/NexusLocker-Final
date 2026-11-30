# File: product_route.py
# Description: Product API routes exposing the service layer to
#              REST calls
# Author: 

from flask import Blueprint, jsonify, request
from backend.errors import ProductNotFoundError

from backend.services.product_service import (
    getLatestProducts,
    getAllProducts,
    getProductById,
    getProductBySlug,
    searchCatalog,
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