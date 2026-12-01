# File: seed.py
# Description: Seed products in SQLite, MongoDB, and the search index.
# Author: Prashant Tawde

import json
import os
import sqlite3
from decimal import Decimal, InvalidOperation
from pathlib import Path

from backend.repositories.mongo import products as mongo_products
from backend.clients.meilisearch_client import client, products_index


SEED_DIR = Path(__file__).resolve().parent
JSON_FILE = SEED_DIR / "products.json"
SCHEMA_FILE = SEED_DIR / "schema.sql"
DATABASE = Path(os.environ["DATABASE_PATH"])


def load_products():
    with JSON_FILE.open("r", encoding="utf-8") as infile:
        data = json.load(infile)

    if isinstance(data, dict):
        data = data.get("products")

    if not isinstance(data, list):
        raise ValueError("products.json must contain a products list.")

    products = []
    seen_keys = set()

    for index, product in enumerate(data, start=1):
        if not isinstance(product, dict):
            raise ValueError(f"Product {index} must be an object.")

        key = product.get("catalog_key")
        name = product.get("name") or product.get("productName")
        description = product.get("description", "")
        category = product.get("category", "")
        stock = product.get("stock", 0)
        date_added = product.get("dateAdded")

        if not isinstance(key, str) or not key.strip():
            raise ValueError(f"Product {index} needs a catalog_key.")

        key = key.strip()

        if key in seen_keys:
            raise ValueError(f"Duplicate catalog_key: {key}")

        seen_keys.add(key)

        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Product {index} needs a name.")

        if not isinstance(description, str) or not isinstance(category, str):
            raise ValueError(
                f"Product {index}: description and category must be strings."
            )

        if type(stock) is not int or stock < 0:
            raise ValueError(
                f"Product {index}: stock must be a nonnegative integer."
            )

        try:
            price = Decimal(str(product.get("price", 0)))
        except (InvalidOperation, ValueError):
            raise ValueError(
                f"Product {index} needs a valid price."
            ) from None

        if not price.is_finite() or price < 0:
            raise ValueError(
                f"Product {index}: price must be finite and nonnegative."
            )

        cents = price * 100

        if cents != cents.to_integral_value():
            raise ValueError(
                f"Product {index}: price cannot have fractions of a cent."
            )

        if date_added is not None:
            if not isinstance(date_added, str) or not date_added.strip():
                raise ValueError(
                    f"Product {index}: dateAdded must be a nonempty string."
                )

        specs = product.get("specs", {})
        variants = product.get("variants", [])

        if not isinstance(specs, dict):
            raise ValueError(f"Product {index}: specs must be an object.")

        if not isinstance(variants, list):
            raise ValueError(f"Product {index}: variants must be a list.")

        for variant in variants:
            if (
                not isinstance(variant, dict)
                or not isinstance(variant.get("color"), str)
                or not variant["color"].strip()
            ):
                raise ValueError(
                    f"Product {index}: each variant needs a color."
                )

        products.append({
            **product,
            "catalog_key": key,
            "name": name.strip(),
            "description": description,
            "category": category,
            "price_cents": int(cents),
            "stock": stock,
            "date_added": date_added,
            "specs": specs,
            "variants": variants,
        })

    return products


def wait_for_task(task):
    result = client.wait_for_task(
        task.task_uid,
        timeout_in_ms=120000,
    )

    if result.status != "succeeded":
        raise RuntimeError(
            f"Meilisearch task failed: {result.error}"
        )


def prepare_database(connection):
    table_exists = connection.execute("""
        SELECT 1
        FROM sqlite_master
        WHERE type = 'table' AND name = 'products'
    """).fetchone()

    # Run the schema only when initializing a new database.
    if not table_exists:
        connection.executescript(
            SCHEMA_FILE.read_text(encoding="utf-8")
        )

    columns = {
        row["name"]
        for row in connection.execute("PRAGMA table_info(products)")
    }

    with connection:
        if "catalog_key" not in columns:
            connection.execute(
                "ALTER TABLE products ADD COLUMN catalog_key TEXT"
            )

        connection.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_products_catalog_key
            ON products(catalog_key)
        """)

    unlinked = connection.execute("""
        SELECT COUNT(*)
        FROM products
        WHERE catalog_key IS NULL OR TRIM(catalog_key) = ''
    """).fetchone()[0]

    if unlinked:
        raise ValueError(
            f"{unlinked} existing products have no catalog_key. "
            "Assign their matching JSON catalog keys before importing "
            "to avoid creating duplicate listings."
        )


def main():
    products = load_products()
    DATABASE.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    try:
        prepare_database(connection)

        mongo_products.create_index("product_id", unique=True)
        mongo_products.create_index("catalog_key", unique=True)

        search_documents = []

        for product in products:
            # Keep existing IDs, prices, and stock. Override dates only
            # when the seed data explicitly supplies one.
            with connection:
                connection.execute("""
                    INSERT INTO products (
                        catalog_key,
                        name,
                        description,
                        category,
                        price_cents,
                        stock,
                        date_added
                    )
                    VALUES (
                        ?, ?, ?, ?, ?, ?,
                        COALESCE(?, CURRENT_TIMESTAMP)
                    )
                    ON CONFLICT(catalog_key) DO UPDATE SET
                        name = excluded.name,
                        description = excluded.description,
                        category = excluded.category,
                        date_added = COALESCE(?, products.date_added)
                """, (
                    product["catalog_key"],
                    product["name"],
                    product["description"],
                    product["category"],
                    product["price_cents"],
                    product["stock"],
                    product["date_added"],
                    product["date_added"],
                ))

                row = connection.execute("""
                    SELECT product_id, price_cents, stock
                    FROM products
                    WHERE catalog_key = ?
                """, (product["catalog_key"],)).fetchone()

            details = {
                "product_id": row["product_id"],
                "catalog_key": product["catalog_key"],
                "name": product["name"],
                "brand": product.get("brand", ""),
                "category": product["category"],
                "description": product["description"],
                "bullet_points": product.get("bullet_points", []),
                "specs": product["specs"],
                "compatibility_notes": product.get(
                    "compatibility_notes", []
                ),
                "variants": product["variants"],
                "source_paths": product.get("source_paths", []),
            }

            mongo_products.replace_one(
                {"product_id": row["product_id"]},
                details,
                upsert=True,
            )

            search_documents.append({
                "product_id": row["product_id"],
                "catalog_key": product["catalog_key"],
                "name": product["name"],
                "brand": details["brand"],
                "category": product["category"],
                "description": product["description"],
                "bullet_points": details["bullet_points"],
                "specs": product["specs"],
                "colors": [
                    variant["color"]
                    for variant in product["variants"]
                ],
                "price_cents": row["price_cents"],
                "stock": row["stock"],
            })

        if search_documents:
            wait_for_task(
                products_index.add_documents(
                    search_documents,
                    primary_key="product_id",
                )
            )

            wait_for_task(
                products_index.update_settings({
                    "searchableAttributes": [
                        "name",
                        "brand",
                        "category",
                        "description",
                        "bullet_points",
                        "specs",
                        "colors",
                    ],
                    "filterableAttributes": [
                        "brand",
                        "category",
                        "colors",
                        "price_cents",
                        "stock",
                    ],
                    "sortableAttributes": ["price_cents"],
                })
            )

        print(
            f"Imported {len(products)} products into SQLite, "
            "MongoDB, and Meilisearch."
        )

    finally:
        connection.close()


if __name__ == "__main__":
    main()