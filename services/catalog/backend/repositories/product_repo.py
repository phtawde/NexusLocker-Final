# File: product_repo.py
# Description: Database operation functions to get and search
#              products from the SQLite database
# Author: Seth Vruvides, Spencer Brekke

from backend.repositories.db import get_db
from backend.models.product import Product
from backend.errors import ProductNotFoundError, InvalidSearchFieldError
from backend.repositories.mongo import products as mongoProducts

import re

# Put columns in the SQL product table in a constant to simplify code
_SQL_PRODUCT_COLUMNS = """
    product_id,
    name,
    description,
    category,
    price_cents,
    stock,
    date_added,
    catalog_key
"""

# Put fields in the Mongo database in a constant to simplify code
_DETAIL_FIELDS = {
    "_id": 0,
    "product_id": 1,
    "brand": 1,
    "bullet_points": 1,
    "specs": 1,
    "compatibility_notes": 1,
    "variants": 1,
    "source_paths": 1,
}

# Put valid search fields in a constant to simplify code
_SEARCH_FIELDS = {
    "product_id": "product_id",
    "catalog_key": "catalog_key",
    "name": "name",
    "description": "description",
    "category": "category",
    "price_cents": "price_cents",
    "stock": "stock",
    "date_added": "date_added",
    "dateAdded": "date_added",
}

# Retrive MongoDB stored product details by id
def _getDetails(product_id):

    details = mongoProducts.find_one(
        {"product_id": product_id},
        _DETAIL_FIELDS,
    )

    if details is None:
        return {}

    details.pop("product_id", None)

    return details

# Row contains a product's SQLite row, while details contain
# its MongoDB data. Combine into one product class object.
def _retrieveProduct(row, details):

    return Product(
        id=row[0],
        name=row[1],
        description=row[2],
        category=row[3],
        price=row[4] / 100,
        stock=row[5],
        dateAdded=row[6],
        details={
            **details,
            "catalog_key": row[7],
        }
    )

# For retriving multiple products, call _retriveProduct recursively
# for each provided SQLite row.
def _retrieveProducts(rows):

    if not rows:
        return []

    productIds = [row[0] for row in rows]

    documents = mongoProducts.find(
        {"product_id": {"$in": productIds}},
        _DETAIL_FIELDS,
    )

    detailsById = {}

    for document in documents:
        productId = document.pop("product_id")
        detailsById[productId] = document

    return [
        _retrieveProduct(
            row,
            detailsById.get(row[0], {}),
        )
        for row in rows
    ]


# Retrive every product's database information and return
# as a list of Product class objects.
def getAll():

    # Get every row in the SQLite products table as a list
    with get_db() as connection:
        rows = connection.execute(
            f"SELECT {_SQL_PRODUCT_COLUMNS} FROM products"
        ).fetchall()

    # Pass the list of rows to _retriveProducts to retrive a product's
    # details and merge them into Product class objects.
    return _retrieveProducts(rows)

# Retrive a single product's database information and return 
# as a Product class object.
def getById(productId):

    # Get product's SQLite database row from product_id
    with get_db() as dbConnection:
        cursor = dbConnection.cursor()

        cursor.execute(
            f"SELECT {_SQL_PRODUCT_COLUMNS} FROM products WHERE product_id = ?",
            (productId,)
        )
        row = cursor.fetchone()

    if not row:
        raise ProductNotFoundError(productId)

    # Call _retriveProduct to combine SQLite data and MongoDB details into a single
    # product class object.
    product = _retrieveProduct(row, _getDetails(productId))

    return product

# Get a product by its catalog key to be used as the product's url slug. 
# Returns a product class object.
def getByCatalogKey(catalogKey):

    # Get product row from SQLite database using catalog_key
    with get_db() as dbConnection:
        cursor = dbConnection.cursor()

        cursor.execute(
            f"SELECT {_SQL_PRODUCT_COLUMNS} FROM products WHERE catalog_key = ?",
            (catalogKey,)
        )
        row = cursor.fetchone()

        if not row:
            return None

        # Call _retriveProduct to combine SQLite data and MongoDB details into a single
        # product class object.
        product = _retrieveProduct(row, _getDetails(row[0]))

        return product


# Use SQLite "LIKE" operator to search for a query in the specified field
def search(field, query):

    column = _SEARCH_FIELDS.get(field)

    if not column:
        raise InvalidSearchFieldError(f"Unknown Field: {field}")

    with get_db() as dbConnection:
        cursor = dbConnection.cursor()

        cursor.execute(
            f"SELECT {_SQL_PRODUCT_COLUMNS} FROM products WHERE {column} LIKE ?",
            (f"%{query}%",)
        )
        rows = cursor.fetchall()
    
    products = _retrieveProducts(rows)

    return products

def addProduct(name, description, category, price, stock):

    catalogKey = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")

    if not catalogKey:
        raise ValueError("Product name must contain an ASCII letter or digit")

    with get_db() as dbConnection:
        cursor = dbConnection.cursor()
        baseKey = catalogKey
        counter = 1

        while True:
            cursor.execute("SELECT product_id FROM products WHERE catalog_key = ?", (catalogKey,))

            if cursor.fetchone() is None:
                break

            catalogKey = f"{baseKey}-{counter}"
            counter += 1

        priceCents = round(price * 100)

        cursor.execute("""
            INSERT INTO products(
                name,
                description,
                category,
                price_cents,
                stock,
                catalog_key
                )VALUES (?, ?, ?, ?, ?, ?)
                """,(
                    name,
                    description,
                    category,
                    priceCents,
                    stock,
                    catalogKey 
                ))

        productID = cursor.lastrowid

    return getById(productID)

def updateProduct(productId, name, description, category, price, stock):

    priceCents = round(price * 100)

    with get_db() as dbConnection:
        cursor = dbConnection.cursor()

        cursor.execute("""
        UPDATE products
        SET name = ?,
            description = ?,
            category = ?,
            price_cents = ?,
            stock = ?
        WHERE product_id = ?
        """, (
            name,
            description,
            category,
            priceCents,
            stock,
            productId
        ))

        if cursor.rowcount == 0:
            raise ProductNotFoundError(productId)

    return getById(productId)

def deleteProduct(productId):

    with get_db() as dbConnection:
        cursor = dbConnection.cursor()

        cursor.execute("DELETE FROM products WHERE product_id = ?", (productId,))

        if cursor.rowcount == 0:
            raise ProductNotFoundError(productId)

    return True

    