-- File: schema.sql
-- Description: Create the SQLite tables and indexes used by the Orders service.
-- Author: NexusLocker project team (individual author unlisted)

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS carts (
    cart_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    version INTEGER NOT NULL DEFAULT 0 CHECK (version >= 0)
);

CREATE TABLE IF NOT EXISTS cart_items (
    cart_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    cart_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),

    UNIQUE (cart_id, product_id),

    FOREIGN KEY (cart_id)
        REFERENCES carts(cart_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS checkouts (
    checkout_id TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    idempotency_key TEXT NOT NULL,
    request_hash TEXT NOT NULL,

    checkout_status TEXT NOT NULL DEFAULT 'pending'
        CHECK (
            checkout_status IN (
                'pending',
                'reserved',
                'order_saved',
                'release_pending',
                'completed',
                'failed'
            )
        ),

    cart_version INTEGER NOT NULL,
    attempt_count INTEGER NOT NULL DEFAULT 0,
    next_attempt_at TEXT,
    last_error TEXT,

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (user_id, idempotency_key)
);

CREATE TABLE IF NOT EXISTS checkout_items (
    checkout_id TEXT NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),

    PRIMARY KEY (checkout_id, product_id),

    FOREIGN KEY (checkout_id)
        REFERENCES checkouts(checkout_id)
);

CREATE TABLE IF NOT EXISTS orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    checkout_id TEXT NOT NULL UNIQUE,
    user_id INTEGER NOT NULL,

    date_placed TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    order_status TEXT NOT NULL DEFAULT 'pending'
        CHECK (
            order_status IN (
                'pending',
                'processing',
                'shipped',
                'delivered',
                'cancelled'
            )
        ),

    subtotal_cents INTEGER NOT NULL CHECK (subtotal_cents >= 0),

    FOREIGN KEY (checkout_id)
        REFERENCES checkouts(checkout_id)
);

CREATE TABLE IF NOT EXISTS order_items (
    order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    product_name TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    purchase_price_cents INTEGER NOT NULL
        CHECK (purchase_price_cents >= 0),

    UNIQUE (order_id, product_id),

    FOREIGN KEY (order_id)
        REFERENCES orders(order_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_orders_user_id
    ON orders(user_id);

CREATE INDEX IF NOT EXISTS idx_checkouts_recovery
    ON checkouts(checkout_status, next_attempt_at);