// File: Cart.jsx
// Description: Cart page to display a user's cart where they can modify
//              their chosen products before checkout.
// Author: Spencer Brekke

import ErrorPopup from "../components/ErrorPopup";
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import CartItem from "../components/CartItem";
import Navbar from "../components/Navbar";
import { apiRequest } from "../services/api.js";
import "../styles/Cart.css";

const currency = new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
});

export default function Cart({ onCheckout }) {
    const navigate = useNavigate();
    const [items, setItems] = useState([]);
    const [loading, setLoading] = useState(true);
    const [updating, setUpdating] = useState(false);
    const [error, setError] = useState("");

    // Load the signed-in user's saved cart when the page opens.
    useEffect(() => {
        let active = true;

        apiRequest("/cart")
            .then((cart) => {
                if (active) setItems(cart.cart_items ?? []);
            })
            .catch((err) => {
                if (!active) return;
                if (err.status === 401) {
                    navigate("/login", { replace: true, state: { returnTo: "/cart" } });
                    return;
                }
                setError(err.message);
            })
            .finally(() => {
                if (active) setLoading(false);
            });

        return () => {
            active = false;
        };
    }, [navigate]);

    async function handleQuantityChange(productId, nextQuantity) {
        if (updating || !Number.isInteger(nextQuantity) || nextQuantity < 1) {
            return;
        }

        setUpdating(true);
        setError("");

        try {
            // PATCH sets the saved total quantity instead of adding to it.
            await apiRequest(
                `/cart/items/${productId}`,
                { quantity: nextQuantity },
                "PATCH"
            );

            // Refresh prices, stock and quantities from the server.
            const cart = await apiRequest("/cart");
            setItems(cart.cart_items ?? []);
        } catch (err) {
            setError(err.message);
        } finally {
            setUpdating(false);
        }
    }

    // Add line totals in cents to avoid floating-point rounding errors.
    const totalCents = items.reduce((total, item) => {
        if (!item.product) return total;
        return total + Math.round(Number(item.product.price) * 100) * item.quantity;
    }, 0);

    const canCheckout =
        !loading &&
        !updating &&
        !error &&
        items.length > 0 &&
        items.every((item) => item.product) &&
        typeof onCheckout === "function";

    return (
        <div className="cart-screen">
            <Navbar />

            <main className="cart-page">
                <section className="cart-items-panel" aria-labelledby="cart-title">
                    <h1 id="cart-title">Your Cart</h1>

                    <ErrorPopup message={error} />

                    {loading ? (
                        <p role="status">Loading your cart...</p>
                    ) : items.length === 0 ? (
                        !error && <p className="cart-empty">Your cart is empty.</p>
                    ) : (
                        <div className="cart-items" aria-busy={updating}>
                            {items.map((item) => (
                                <CartItem
                                    key={item.product_id}
                                    item={item}
                                    onQuantityChange={updating ? null : handleQuantityChange}
                                />
                            ))}
                        </div>
                    )}

                    {updating && <p role="status">Updating your cart...</p>}
                </section>

                <aside className="cart-order-summary" aria-labelledby="summary-title">
                    <h2 id="summary-title">Order Summary</h2>

                    <dl className="cart-total" aria-live="polite">
                        <dt>Total:</dt>
                        <dd>
                            {loading || (error && items.length === 0)
                                ? "—"
                                : currency.format(totalCents / 100)}
                        </dd>
                    </dl>

                    <button
                        type="button"
                        className="cart-checkout-button"
                        disabled={!canCheckout}
                        onClick={() => onCheckout?.(items)}
                    >
                        Checkout
                    </button>
                </aside>
            </main>
        </div>
    );
}
