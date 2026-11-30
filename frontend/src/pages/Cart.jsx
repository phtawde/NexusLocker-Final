// File: Cart.jsx
// Description: Cart page to display a user's cart where they can modify
//              their chosen products before checkout.
// Author: Spencer Brekke

import { useState } from "react";
import CartItem from "../components/CartItem";

export default function Cart({ cart_items = [] }) {
    const [items, setItems] = useState(cart_items);

    function handleQuantityChange(productId, nextQuantity) {
        if (!Number.isInteger(nextQuantity) || nextQuantity < 1) {
            return;
        }

        setItems((currentItems) =>
            currentItems.map((item) =>
                item.product_id === productId
                    ? { ...item, quantity: nextQuantity }
                    : item
            )
        );
    }

    return (
        <main className="cart-page">
            {items.length === 0 ? (
                <p>Your cart is empty.</p>
            ) : (
                items.map((item) => (
                    <CartItem
                        key={item.product_id}
                        item={item}
                        onQuantityChange={handleQuantityChange}
                    />
                ))
            )}
        </main>
    );
}