-- File: schema.sql
-- Description: Create the SQLite tables and indexes used by the Catalog service.
-- Author: NexusLocker project team (individual author unlisted)

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    category TEXT NOT NULL DEFAULT '',
    price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
    stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    date_added TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS reservations (
    checkout_id TEXT PRIMARY KEY,
    reservation_status TEXT NOT NULL DEFAULT 'reserved'
        CHECK (
            reservation_status IN (
                'reserved',
                'committed',
                'released',
                'expired'
            )
        ),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reservation_items (
    checkout_id TEXT NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    product_name TEXT NOT NULL,
    unit_price_cents INTEGER NOT NULL CHECK (unit_price_cents >= 0),

    PRIMARY KEY (checkout_id, product_id),

    FOREIGN KEY (checkout_id)
        REFERENCES reservations(checkout_id),

    FOREIGN KEY (product_id)
        REFERENCES products(product_id)
);

CREATE INDEX IF NOT EXISTS idx_reservations_expiration
    ON reservations(reservation_status, expires_at);