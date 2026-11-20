# File: session.py
# Description: Define Session class
# Author: Prashant Tawde

class Session:
    def __init__(self, sessionId, email):
        self._sessionId = sessionId
        self._email = email

    def getId(self):
        return self._sessionId

    def getEmail(self):
        return self._email