// File: Cart.jsx
// Description: Cart page to display a user's cart where they can modify
//              their chosen products before checkout.
// Author: Spencer Brekke

import { useState } from "react";


export default function Cart({ cart_items = []}) {
    const [items, setItems] = useState(cart_items);

    function handleQuantityChange(productId, nextQuantity) {
        setItems((currentItems) =>
            currentItems.map((item) =>
                items.productId == productId
                ? { ...items, quantity: nextQuantity}
                : item
            )
        )       
    }
    return (
        <main className="cart-page">
            {items.map((item) => (
                <CartItem
                key = {item.productId}
                item = {item}
                onQuantityChange = {handleQuantityChange}
                />
            ))}
        </main>
    );
}
