# File: product_service.py
# Description: Get and search products without directly touching the
#              database
# Author: Prashant Tawde, Seth Vruvides

from backend.repositories.product_repo import (
    search,
    getAll,
    getById,
    getByCatalogKey
)

from backend.clients.meilisearch_client import products_index as productsIndex
from backend.errors import InvalidSearchFieldError, ProductNotFoundError
from meilisearch.errors import MeilisearchApiError, MeilisearchCommunicationError

def searchProducts(field, query):

    # Validate search fields and call repo function "search"

    productColumns = {
        "product_id",
        "catalog_key",
        "name",
        "description",
        "category",
        "price_cents",
        "stock",
        "date_added",
        "dateAdded",
    }

    if field not in productColumns:
        raise InvalidSearchFieldError(field)
 
    return search(field, query)

def getProductById(productId):

    # Middle-man function so repo function "getById" isn't exposed directly

    product = getById(productId)

    return product

def getProductBySlug(catalogKey):
    key = getByCatalogKey(catalogKey)
    return key

def getLatestProducts(count):

    # Sort product by add date and then get the first "count" from the product list

    if type(count) is not int:
        raise ValueError("Count must be an int.")

    if count < 1:
        raise ValueError("Count must be more than 0.")

    products = getAll()

    products.sort(
        key=lambda product: product.getDateAdded(),
        reverse=True
    )

    return products[:count]


def getAllProducts():

    # Middle-man function so repo function "getAll" isn't exposed directly

    products = getAll()

    return products 

def _sqlSearch(query):

    result = [product.getDict()
              for product in searchProducts("name", query)[:20]]

    return result

def searchCatalog(query):
    query = query.strip()

    if not query:
        return []

    try:
        results = productsIndex.search(query, {"limit": 20})

    except Exception:
        return _sqlSearch(query)
    
    products = []

    for hit in results["hits"]:
        try:
            # Return current SQLite prices and stock.
            product = getById(hit["product_id"])
        except ProductNotFoundError:
            continue

        products.append(product.getDict())

    return products


# Validate the basic inventory fields before writing to the repository.
def _validateProduct(name, description, category, price, stock):
    from decimal import Decimal, InvalidOperation

    if not isinstance(name, str) or not name.strip():
        raise ValueError("Product name is required")
    if not isinstance(description, str):
        raise ValueError("Description must be a string")
    if not isinstance(category, str) or not category.strip():
        raise ValueError("Category is required")
    if type(stock) is not int or not 0 <= stock <= 9223372036854775807:
        raise ValueError("Stock must be a nonnegative integer")

    try:
        price = Decimal(str(price))
    except (InvalidOperation, ValueError):
        raise ValueError("Price must be a valid number") from None
    if not price.is_finite() or price < 0:
        raise ValueError("Price must be finite and nonnegative")
    cents = price * 100
    if cents != cents.to_integral_value() or cents > 9223372036854775807:
        raise ValueError("Price must fit in the database and use whole cents")

    return name.strip(), description.strip(), category.strip(), price, stock


def addProduct(name, description, category, price, stock):
    from backend.repositories import product_repo
    return product_repo.addProduct(
        *_validateProduct(name, description, category, price, stock)
    )


def updateProduct(productId, name, description, category, price, stock):
    from backend.repositories import product_repo
    return product_repo.updateProduct(
        productId, *_validateProduct(name, description, category, price, stock)
    )


def deleteProduct(productId):
    from backend.repositories import product_repo
    return product_repo.deleteProduct(productId)
