import json
import os
import sqlite3
from decimal import Decimal, InvalidOperation
from pathlib import Path

SEED_DIR = Path(__file__).resolve().parent
JSON_FILE = SEED_DIR / "products.json"
SCHEMA_FILE = SEED_DIR / "schema.sql"
DATABASE = Path(os.environ["DATABASE_PATH"])


def load_products():
    # Load either a JSON list or {"products": [...]}.
    with JSON_FILE.open("r", encoding="utf-8") as infile:
        data = json.load(infile)

    if isinstance(data, dict):
        data = data.get("products")

    if not isinstance(data, list):
        raise ValueError("products.json must contain a products list.")

    products = []

    for index, product in enumerate(data, start=1):
        if not isinstance(product, dict):
            raise ValueError(f"Product {index} must be an object.")

        name = product.get("productName")
        description = product.get("description", "")
        category = product.get("category", "")
        stock = product.get("stock", 0)
        date_added = product.get("dateAdded")

        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Product {index} needs a productName.")

        if not isinstance(description, str) or not isinstance(category, str):
            raise ValueError(
                f"Product {index}: description and category must be strings."
            )

        if type(stock) is not int or stock < 0:
            raise ValueError(
                f"Product {index}: stock must be a nonnegative integer."
            )

        try:
            price = Decimal(str(product["price"]))
        except (KeyError, InvalidOperation, ValueError):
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

        products.append((
            name.strip(),
            description,
            category,
            int(cents),
            stock,
            date_added,
        ))

    return products


def main():
    products = load_products()
    DATABASE.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE)

    try:
        connection.executescript(
            SCHEMA_FILE.read_text(encoding="utf-8")
        )

        with connection:
            # Initial import only: prevent repeated product duplication.
            existing_count = connection.execute(
                "SELECT COUNT(*) FROM products"
            ).fetchone()[0]

            if existing_count:
                raise ValueError(
                    "Products table is not empty. "
                    "Skipping seed to avoid duplicate products "
                    "or overwriting inventory."
                )

            connection.executemany(
                """
                INSERT INTO products (
                    name,
                    description,
                    category,
                    price_cents,
                    stock,
                    date_added
                )
                VALUES (
                    ?, ?, ?, ?, ?,
                    COALESCE(?, CURRENT_TIMESTAMP)
                )
                """,
                products,
            )

        print(f"Inserted {len(products)} products from {JSON_FILE.name}.")

    finally:
        connection.close()


if __name__ == "__main__":
    main()