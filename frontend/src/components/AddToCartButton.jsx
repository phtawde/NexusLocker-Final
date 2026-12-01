// File: AddToCartButton.jsx
// Description: Add a product to the cart and display the result.
// Author: NexusLocker project team (individual author unlisted)

import ErrorPopup from "./ErrorPopup";
import { useState } from "react";
import { apiRequest } from "../services/api.js";

export default function AddToCartButton({ product }) {
  const [adding, setAdding] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const outOfStock = product.stock <= 0;

  async function handleAddToCart() {
    setAdding(true);
    setMessage("");
    setError("");

    try {
      await apiRequest(
        "/cart/items",
        {
          product_id: product.id,
          quantity: 1,
        },
        "POST"
      );

      setMessage("Added to your cart.");
    } catch (err) {
      setError(err.message);
    } finally {
      setAdding(false);
    }
  }

  return (
    <div className="add-to-cart">
      <button
        type="button"
        className="add-to-cart-button"
        disabled={adding || outOfStock}
        onClick={handleAddToCart}
      >
        {outOfStock
          ? "Out of stock"
          : adding
            ? "Adding..."
            : "Add to Cart"}
      </button>

      {message && <p role="status">{message}</p>}
      <ErrorPopup message={error} />
    </div>
  );
}