# File: user.py
# Description: User object built from SQLite table
# Author: Spencer Brekke

class User:
    def __init__(self, email, firstName, lastName, isAdmin, passwordHash, userId=None):
        self._userId = userId
        self._email = email
        self._firstName = firstName
        self._lastName = lastName
        self._isAdmin = isAdmin
        self._passwordHash = passwordHash

    def getId(self):
        return self._userId

    def getEmail(self):
        return self._email

    def getName(self):
        return [self._firstName, self._lastName]

    def checkAdmin(self):
        return self._isAdmin

    def getPasswordHash(self):
        return self._passwordHash

    def getAttributes(self):
        return [self._email, self._firstName,
                self._lastName, self._isAdmin]