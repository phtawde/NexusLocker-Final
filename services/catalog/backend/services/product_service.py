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
