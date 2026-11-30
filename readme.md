# Minimal admin inventory patch

This patch is based on NewestNexusslocker.zip. Copy the seven files into the matching locations in your project. The ZIP contains changed files only. It preserves Seth's existing comments and page structure.

## Start the services

From the project root:

```powershell
docker compose up -d --build accounts catalog frontend redis mongodb meilisearch
```

Use http://localhost:5173/admin and sign in with an existing administrator account. This command intentionally starts the services required for the admin page; the unrelated orders/worker implementation in the uploaded repository is still incomplete.

The catalog database must already have been initialized with the existing seed process, including catalog_key and its unique index. No schema changes or database reset are needed for this patch.

For a different frontend origin, include that exact origin in catalog's CSRF_TRUSTED_ORIGINS in compose.yaml, as well as the accounts service's existing trusted origins configuration.

## Files changed

- frontend/src/pages/Admin.jsx: fix user/payload typos, URL template literals, className, save cleanup and visible error/success messages.
- services/accounts/backend/routes/auth_route.py: return the verified user's isAdmin flag.
- services/catalog/backend/routes/products_route.py: add protected POST/PUT/DELETE routes, verify the session through accounts, validate browser origin, and return JSON errors.
- services/catalog/backend/services/product_service.py: validate the basic inventory fields and call Seth's repository functions.
- services/catalog/backend/repositories/product_repo.py: remove spaces from duplicate slug suffixes and reject an empty generated slug.
- services/catalog/requirements.txt: add requests for the accounts call.
- compose.yaml: give catalog ACCOUNTS_URL and CSRF_TRUSTED_ORIGINS.

## Scope

This patch enables the existing form's basic inventory operations: name, description, category, price and available stock. A product with reservation history returns a clear 409 conflict instead of being deleted. Existing product catalog keys stay stable after a rename.

It does not implement photos, MongoDB specification editing, Meilisearch synchronization, orders or checkout. Newly added products have no photo folder/specification data and will not be indexed in Meilisearch by this patch. Existing search terms can also remain stale after a rename until the search index is updated. The product list and direct product links read current SQLite data.

Treat stock in this form as available, unreserved stock, consistent with the reservation implementation. This patch does not add a reservation-aware inventory adjustment workflow.

## Validation

- 21 isolated API checks passed using actual temporary SQLite databases and mocked accounts, MongoDB and Meilisearch.
- Verified the admin identity JSON and frontend permission/save handlers.
- All six existing account/cart tests passed.
- The full Docker stack, Vite production build and browser interaction were not run.
