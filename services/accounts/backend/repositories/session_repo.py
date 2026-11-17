import json

from backend.repositories.redis_db import redisClient

SESSION_PREFIX = "session:"


def _getSessionKey(sessionId):
    return f"{SESSION_PREFIX}{sessionId}"


def saveSession(sessionId, sessionData, ttlSeconds):
    redisClient.setex(
        _getSessionKey(sessionId),
        ttlSeconds,
        json.dumps(sessionData),
    )


def getSession(sessionId):
    rawValue = redisClient.get(_getSessionKey(sessionId))

    if rawValue is None:
        return None

    return json.loads(rawValue)


def refreshSession(sessionId, ttlSeconds):
    redisClient.expire(_getSessionKey(sessionId), ttlSeconds)


def deleteSession(sessionId):
    redisClient.delete(_getSessionKey(sessionId))