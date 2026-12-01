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
        json.dumps(session.getUserId()),
    )

def getSession(sessionId):
    rawValue = redisClient.get(f"session:{sessionId}")

    if rawValue is None:
        return None

    userId = json.loads(rawValue)
    if type(userId) is not int or userId < 1:
        return None

    return Session(
        sessionId=sessionId,
        userId=userId,
    )


def refreshSession(sessionId, ttl):
    redisClient.expire(f"session:{sessionId}", ttl)


def deleteSession(sessionId):
    redisClient.delete(f"session:{sessionId}")