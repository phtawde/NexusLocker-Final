# File: session.py
# Description: Define Session class
# Author: Prashant Tawde

class Session:
    def __init__(self, sessionId, userId):
        self._sessionId = sessionId
        self._userId = userId

    def getId(self):
        return self._sessionId

    def getUserId(self):
        return self._userId