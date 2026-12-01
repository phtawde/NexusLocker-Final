# File: cart_test.py
# Description: Test cart item quantity rules.
# Author: NexusLocker project team (individual author unlisted)

# Basic cart validation tests. No database or other services are needed.
import unittest
from backend.models.cart import CartItem


class CartTests(unittest.TestCase):
    def test_invalid_quantity(self):
        for quantity in [0, -1, 1.5, "2", True]:
            with self.subTest(quantity=quantity):
                with self.assertRaises(ValueError):
                    CartItem(id=1, product_id=100, quantity=quantity)

    def test_failed_update_fallback(self):
        item = CartItem(id=1, product_id=100, quantity=2)

        with self.assertRaises(ValueError):
            item.updateQuantity(0)
        
        self.assertEqual(item.getQuantity(), 2)
