// File: CartItem.jsx
// Description: React component that puts together a cart item's product info so
//              Cart.jsx can reuse for different cart items.
// Author: Spencer Brekke

import { useState } from "react";

export default function CartItem({ item, onQuantityChange }) {
    const [failedImageUrl, setFailedImageUrl] = useState(null);
    const { product, quantity, product_id: productId } = item;

    if (!product) {
        return (
            <article className="cart-item cart-item-unavailable">
                <p>This product is no longer available.</p>
            </article>
        );
    }

    const imageFolder =
        product.variants?.[0]?.source_paths?.[0] ??
        product.source_paths?.[0];

    const imageUrl = imageFolder
        ? `${import.meta.env.BASE_URL}assets/product_photos/${
            imageFolder.split("/").map(encodeURIComponent).join("/")
        }/thumbnail.jpg`
        : null;

    const lineTotal = new Intl.NumberFormat("en-US", {
        style: "currency",
        currency: "USD",
    }).format(Math.round(Number(product.price) * 100) * quantity / 100);

    const atStockLimit = Number.isInteger(product.stock) && quantity >= product.stock;

    return (
        <article className="cart-item">
            <div className="cart-item-page">
                {imageUrl && failedImageUrl !== imageUrl ? (
                    <img
                        src={imageUrl}
                        alt={product.name}
                        loading="lazy"
                        onError={() => setFailedImageUrl(imageUrl)}
                    />
                ) : (
                    <span>No image available</span>
                )}
            </div>

            <div className="cart-item-content">
                <div className="cart-item-summary">
                    <h2 className="cart-item-title">
                        {product.brand && <strong>{product.brand} - </strong>}
                        {product.name}
                    </h2>

                    <p className="cart-item-price">{lineTotal}</p>
                </div>

                <div
                    className="cart-item-quantity"
                    role="group"
                    aria-label={`Quantity for ${product.name}`}
                >
                    <button
                        type="button"
                        aria-label={`Decrease quantity of ${product.name}`}
                        disabled={!onQuantityChange || quantity <= 1}
                        onClick={() => onQuantityChange(productId, quantity - 1)}
                    >
                        −
                    </button>

                    <span aria-live="polite">{quantity}</span>

                    <button
                        type="button"
                        aria-label={`Increase quantity of ${product.name}`}
                        disabled={!onQuantityChange || atStockLimit}
                        onClick={() => onQuantityChange(productId, quantity + 1)}
                    >
                        +
                    </button>
                </div>
            </div>
        </article>
    );
}
