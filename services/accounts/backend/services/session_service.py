# File: session_service.py
# Description: Create, retrieve, and delete login sessions.
# Author: NexusLocker project team (individual author unlisted)

import secrets

from backend.models.session import Session
from backend.repositories import session_repo

TTL = 60 * 60 * 24


def createSession(user):
    # Generate and persist a new session for the authenticated user.
    session = Session(
        sessionId=secrets.token_urlsafe(32),
        userId=user.getId(),
    )

    session_repo.createSession(session, TTL)

    return session


def getSession(sessionId):
    # Retrieve a session when a session ID was supplied.
    if not sessionId:
        return None

    return session_repo.getSession(sessionId)


def deleteSession(sessionId):
    # Invalidate a session when a session ID was supplied.
    if sessionId:
        session_repo.deleteSession(sessionId)