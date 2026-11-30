# File: catalog_client.py
# Description: Cient script to link the orders microservice
#              to the catalog microservice.
# Author: Prashant Tawde

import os
from urllib.parse import quote
import requests

from backend.errors import CatalogRequestError, CatalogUnavailableError


def _request(method, path, payload=None, internal=True):
    baseUrl = os.environ["CATALOG_URL"].rstrip("/")
    headers = {}

    # Reservation operations require token authentication
    if internal:
        token = os.environ.get("INTERNAL_API_TOKEN")

        if not token:
            raise RuntimeError("INTERNAL_API_TOKEN is not configured")

        headers["Authorization"] = f"Bearer {token}"

    try:
        response = requests.request(
            method,
            f"{baseUrl}{path}",
            json=payload,
            headers=headers,
            timeout=(3, 15),
            allow_redirects=False,
        )
    except requests.RequestException as error:
        raise CatalogUnavailableError(
            "Catalog request failed"
        ) from error

    if response.status_code >= 500:
        raise CatalogUnavailableError(
            "Catalog service is unavailable"
        )

    if not 200 <= response.status_code < 300:
        try:
            data = response.json()
            message = (
                data.get("error", "Catalog rejected the request")
                if isinstance(data, dict)
                else "Catalog rejected the request"
            )
        except ValueError:
            message = "Catalog rejected the request"

        raise CatalogRequestError(message, response.status_code)

    try:
        data = response.json()
    except ValueError as error:
        raise CatalogUnavailableError(
            "Catalog returned invalid JSON"
        ) from error

    if not isinstance(data, dict):
        raise CatalogUnavailableError(
            "Catalog returned an unexpected response"
        )

    return data


# Get product from catalog
def getProduct(productId):
    # Getting products doesn't require token authentication
    return _request(
        "GET",
        f"/api/products/{quote(str(productId), safe='')}",
        internal=False,
    )


# Convert CartItems or dictionaries into the reservation request
def reserveInventory(checkoutId, items):

    quantities = {}

    # Combine duplicate products into one quantity per product
    for item in items:
        if isinstance(item, dict):
            productId = item.get("product_id")
            quantity = item.get("quantity")
        else:
            productId = item.getProductId()
            quantity = item.getQuantity()

        if type(productId) is not int or productId < 1:
            raise ValueError("product_id must be a positive integer")

        if type(quantity) is not int or quantity < 1:
            raise ValueError("quantity must be a positive integer")

        quantities[productId] = quantities.get(productId, 0) + quantity

    payload = {
        "checkout_id": checkoutId,
        "items": [
            {"product_id": productId, "quantity": quantity}
            for productId, quantity in sorted(quantities.items())
        ],
    }

    return _request("POST", "/api/reservations", payload)



# Get a reservation record
def getReservation(checkoutId):
    return _request(
        "GET",
        f"/api/reservations/{quote(str(checkoutId), safe='')}",
    )


# Commit reservation
def commitReservation(checkoutId):
    return _request(
        "POST",
        f"/api/reservations/{quote(str(checkoutId), safe='')}/commit",
    )


# Release reservation
def releaseReservation(checkoutId):
    return _request(
        "POST",
        f"/api/reservations/{quote(str(checkoutId), safe='')}/release",
    )