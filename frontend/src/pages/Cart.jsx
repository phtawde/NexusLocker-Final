// File: Cart.jsx
// Description: Cart page to display a user's cart where they can modify
//              their chosen products before checkout.
// Author: Spencer Brekke

import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import CartItem from "../components/CartItem";
import ErrorPopup from "../components/ErrorPopup";
import Navbar from "../components/Navbar";
import { apiRequest } from "../services/api.js";
import "../styles/Cart.css";

const currency = new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
});

export default function Cart() {
    const navigate = useNavigate();
    const checkoutKey = useRef(null);

    const [items, setItems] = useState([]);
    const [loading, setLoading] = useState(true);
    const [updating, setUpdating] = useState(false);
    const [checkingOut, setCheckingOut] = useState(false);
    const [checkoutPending, setCheckoutPending] = useState(false);
    const [checkoutMessage, setCheckoutMessage] = useState("");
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
                    navigate("/login", {
                        replace: true,
                        state: { returnTo: "/cart" },
                    });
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

    const canCheckout =
        !loading &&
        !updating &&
        !checkingOut &&
        (checkoutPending ||
            (items.length > 0 && items.every((item) => item.product)));

    async function handleQuantityChange(productId, nextQuantity) {
        if (
            updating ||
            checkingOut ||
            checkoutPending ||
            !Number.isInteger(nextQuantity) ||
            nextQuantity < 1
        ) {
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

    async function handleRemoveItem(productId) {
        if (updating || checkingOut || checkoutPending) return;

        setUpdating(true);
        setError("");

        try {
            await apiRequest(`/cart/items/${productId}`, null, "DELETE");
            setItems((currentItems) =>
                currentItems.filter((item) => item.product_id !== productId)
            );
        } catch (err) {
            setError(err.message);
        } finally {
            setUpdating(false);
        }
    }

    async function handleCheckout() {
        if (!canCheckout) return;

        setCheckingOut(true);
        setCheckoutMessage("");
        setError("");

        try {
            // Reuse this key until the server confirms success or failure.
            checkoutKey.current ??= crypto.randomUUID();
            setCheckoutPending(true);

            const response = await fetch("/api/checkout", {
                method: "POST",
                headers: { "Idempotency-Key": checkoutKey.current },
            });

            if (response.status === 401) {
                navigate("/login", {
                    replace: true,
                    state: { returnTo: "/cart" },
                });
                return;
            }

            const result = await response.json().catch(() => null);

            if (response.status === 202) {
                setCheckoutMessage(
                    "Checkout is still processing. Click Retry Checkout to check the same attempt."
                );
                return;
            }

            if (result?.status === "failed") {
                checkoutKey.current = null;
                setCheckoutPending(false);
            }

            if (!response.ok || result?.status !== "completed") {
                throw new Error(
                    result?.error ||
                        `Checkout could not be confirmed (${response.status}).`
                );
            }

            checkoutKey.current = null;
            setCheckoutPending(false);
            setCheckoutMessage(`Order #${result.order_id} placed.`);

            try {
                const cart = await apiRequest("/cart");
                setItems(cart.cart_items ?? []);
            } catch {
                setItems([]);
                setCheckoutMessage(
                    `Order #${result.order_id} placed. Refresh to reload your cart.`
                );
            }
        } catch (err) {
            setError(err.message);
        } finally {
            setCheckingOut(false);
        }
    }

    // Add line totals in cents to avoid floating-point rounding errors.
    const totalCents = items.reduce((total, item) => {
        if (!item.product) return total;
        return total + Math.round(Number(item.product.price) * 100) * item.quantity;
    }, 0);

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
                                    onQuantityChange={
                                        updating || checkingOut || checkoutPending
                                            ? null
                                            : handleQuantityChange
                                    }
                                    onRemove={
                                        updating || checkingOut || checkoutPending
                                            ? null
                                            : handleRemoveItem
                                    }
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
                        onClick={handleCheckout}
                    >
                        {checkingOut
                            ? "Checking out..."
                            : checkoutPending
                              ? "Retry Checkout"
                              : "Checkout"}
                    </button>

                    {checkoutMessage && <p role="status">{checkoutMessage}</p>}
                </aside>
            </main>
        </div>
    );
}