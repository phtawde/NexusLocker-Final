# File: auth_test.py
# Description: Test account registration and login behavior with mocked dependencies.
# Author: NexusLocker project team (individual author unlisted)

# Basic account tests. Repository calls are mocked: no real database is used.
import unittest
from unittest.mock import patch
from werkzeug.security import generate_password_hash, check_password_hash
from backend.models.user import User
from backend.services import auth_service


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.password = "test-password-123"
        self.user = User(
            "shopper@example.test", "Test", "Shopper", False,
            generate_password_hash(self.password),
        )

    def test_correct_password(self):
        with patch.object(auth_service, "getByEmail", return_value=self.user):
            result = auth_service.login("shopper@example.test", self.password)
        self.assertIs(result, self.user)

    def test_wrong_password(self):
        with patch.object(auth_service, "getByEmail", return_value=self.user):
            result = auth_service.login("shopper@example.test", "wrong-password")
        self.assertIsNone(result)

    def test_password_hash(self):
        with patch.object(auth_service, "getByEmail", return_value=None):
            with patch.object(auth_service, "addUser", return_value=True) as save:
                result = auth_service.register(
                    "new@example.test", "New", "Shopper", self.password
                )
        self.assertTrue(result)
        saved_user = save.call_args.args[0]
        self.assertNotEqual(saved_user.getPasswordHash(), self.password)
        self.assertTrue(check_password_hash(saved_user.getPasswordHash(), self.password))

    def test_duplicate_email(self):
        with patch.object(auth_service, "getByEmail", return_value=self.user):
            with patch.object(auth_service, "addUser") as save:
                with self.assertRaises(ValueError):
                    auth_service.register(
                        "shopper@example.test", "Test", "Shopper", self.password
                    )
                save.assert_not_called()
