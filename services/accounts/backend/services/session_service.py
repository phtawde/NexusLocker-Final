import secrets

from backend.repositories.session_repo import (
    saveSession,
    getSession,
    refreshSession,
    deleteSession,
)

SESSION_TTL_SECONDS = 60 * 60 * 24


def createSession(user):
    sessionId = secrets.token_urlsafe(32)

    sessionData = {
        "email": user.getEmail(),
        "isAdmin": user.checkAdmin(),
    }

    saveSession(sessionId, sessionData, SESSION_TTL_SECONDS)

    return sessionId


def getSessionData(sessionId):
    if not isinstance(sessionId, str) or not sessionId:
        return None

    sessionData = getSession(sessionId)

    if sessionData is None:
        return None

    refreshSession(sessionId, SESSION_TTL_SECONDS)
    return sessionData


def clearSession(sessionId):
    if not isinstance(sessionId, str) or not sessionId:
        return

    deleteSession(sessionId)