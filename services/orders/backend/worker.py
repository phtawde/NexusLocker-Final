# File: worker.py
# Description: Retry unfinished checkouts in the background
# Author: Prashant Tawde

import time
from contextlib import closing

from backend.repositories.db import get_db
from backend.services import checkout_service


POLL_SECONDS = 10
RETRY_SECONDS = 30
BATCH_SIZE = 20


# Find unfinished checkouts that are ready for another attempt
def getPendingCheckouts():
    with closing(get_db()) as connection:
        rows = connection.execute(
            """
            SELECT checkout_id
            FROM checkouts
            WHERE checkout_status IN (
                'pending',
                'reserved',
                'order_saved',
                'release_pending'
            )
            AND (
                next_attempt_at IS NULL
                OR next_attempt_at <= CURRENT_TIMESTAMP
            )
            ORDER BY created_at
            LIMIT ?
            """,
            (BATCH_SIZE,),
        ).fetchall()

    return [row[0] for row in rows]


# Record the failed attempt without changing its checkout state
def scheduleRetry(checkoutId):
    with closing(get_db()) as connection:
        with connection:
            connection.execute(
                """
                UPDATE checkouts
                SET attempt_count = attempt_count + 1,
                    next_attempt_at = datetime('now', ?),
                    last_error = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE checkout_id = ?
                AND checkout_status NOT IN ('completed', 'failed')
                """,
                (
                    f"+{RETRY_SECONDS} seconds",
                    "Recovery attempt failed",
                    checkoutId,
                ),
            )


# Process one batch of pending checkouts
def runOnce(recoverCheckout):
    for checkoutId in getPendingCheckouts():
        try:
            recoverCheckout(checkoutId)

        except Exception:
            scheduleRetry(checkoutId)


def main():
    recoverCheckout = getattr(
        checkout_service,
        "recoverCheckout",
        None,
    )

    if not callable(recoverCheckout):
        raise RuntimeError(
            "Implement checkout_service.recoverCheckout(checkoutId) "
            "before starting the worker"
        )

    try:
        while True:
            try:
                runOnce(recoverCheckout)

            except Exception:
                # Wait and retry if database access fails
                pass

            time.sleep(POLL_SECONDS)

    except KeyboardInterrupt:
        return


if __name__ == "__main__":
    main()