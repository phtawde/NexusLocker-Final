# File: session_repo.py
# Description: Create, retrieve, and delete sessions from the
#              redis database
# Author: Prashant Tawde

import json

from backend.repositories.redis_db import redisClient
from backend.models.session import Session


def createSession(session, ttl):
    # Store the session model in Redis with an expiration.
    redisClient.setex(
        f"session:{session.getId()}",
        ttl,
        json.dumps(session.getEmail()),
    )

def getSession(sessionId):
    rawValue = redisClient.get(f"sessionId:{sessionId}")

    if rawValue is None:
        return None

    return Session (
        sessionId=sessionId,
        email=json.loads(rawValue),
    )


def refreshSession(sessionId, ttl):
    redisClient.expire(f"session:{sessionId}", ttl)


def deleteSession(sessionId):
    redisClient.delete(f"session:{sessionId}")