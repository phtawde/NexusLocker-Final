# File: accounts_client.py
# Description: Cient script to link the orders microservice
#              to the account microservice.
# Author: Prashant Tawde

import os
import requests

from backend.errors import AccountsUnavailableError


def getCurrentUser(sessionId):
    # User isn't signed in
    if not sessionId:
        return None

    baseUrl = os.environ["ACCOUNTS_URL"].rstrip("/")

    try:
        response = requests.get(
            f"{baseUrl}/api/auth/me",
            cookies={"sessionId": sessionId},
            timeout=(3, 10),
            allow_redirects=False,
        )
    except requests.RequestException as error:
        raise AccountsUnavailableError(
            "Unable to contact accounts service"
        ) from error

    if response.status_code == 401:
        return None

    if response.status_code != 200:
        raise AccountsUnavailableError(
            "Accounts returned an unexpected status"
        )

    try:
        data = response.json()
    except ValueError as error:
        raise AccountsUnavailableError(
            "Accounts returned invalid JSON"
        ) from error

    if not isinstance(data, dict) or "user" not in data:
        raise AccountsUnavailableError(
            "Accounts returned an unexpected response"
        )

    user = data["user"]

    # Accounts returns {"user": null} for an invalid or expired session.
    if user is None:
        return None

    if (
        not isinstance(user, dict)
        or not isinstance(user.get("email"), str)
        or not user["email"].strip()
    ):
        raise AccountsUnavailableError(
            "Accounts returned an invalid user"
        )

    return user