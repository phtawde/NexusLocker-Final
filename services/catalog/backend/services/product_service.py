# File: product_service.py
# Description: Get and search products without directly touching the
#              database
# Author: Prashant Tawde, Seth Vruvides

from backend.repositories.product_repo import getMetadata
from backend.repositories.product_repo import search, getAll, getById, getMetadata
from backend.errors import InvalidSearchFieldError, ProductNotFoundError


def searchProducts(field, query):

    # Validate search fields and call repo function "search"

    productColumns = ["product_id", "name", "description", "price", "stock", "dateAdded"]

    if field not in productColumns:
        raise InvalidSearchFieldError(field)
 
    return search(field, query)

def getProductById(productId):

    # Middle-man function so repo function "getById" isn't exposed directly

    product = getById(productId)

    return product

def getLatestProducts(count):

    # Sort product by add date and then get the first "count" from the product list

    if type(count) is not int:
        raise ValueError("Count must be an int.")

    if count < 1:
        raise ValueError("Count must be more than 0.")

    products = getAll()

    products.sort(
        key=lambda product: product.getDateAdded(), reverse=True
    )

    return products[:count]


def getAllProducts():

    # Middle-man function so repo function "getAll" isn't exposed directly

    products = getAll()

    return products 

def getProductDetails(product_id):
    product = getById(product_id)

    details = product.getDict()
    details.update(getMetadata(product_id))

    return details

def searchCatalog(query):
    query = query.strip()

    if not query:
        return []

    results = products_index.search(query, {"limit": 20})

    products = []

    for hit in results["hits"]:
        try:
            # Return current SQLite prices and stock.
            product = getById(hit["product_id"])
        except ProductNotFoundError:
            continue

        products.append(product.getDict())
