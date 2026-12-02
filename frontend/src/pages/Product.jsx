// File: Product.jsx
// Description: React page for viewing a product's details and adding to cart.
// Author: Prashant Tawde

import ErrorPopup from "../components/ErrorPopup";
import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import ProductViewer from "../components/ProductViewer";
import Navbar from "../components/Navbar";
import { apiRequest } from "../services/api.js";
import AddToCartButton from "../components/AddToCartButton";

// Build the url pointing to the product's thumbnail image.
function getThumbnailUrl(folder) {
  return `${import.meta.env.BASE_URL}assets/product_photos/${encodeURIComponent(folder)}/thumbnail.jpg`;
}

// Converts stored specs such as 'maximum_dpi' to normal text 'maximum dpi'.
function formatSpecLabel(label) {
  return label.replace(/_/g, " ");
}

// Map JSON values to their plaintext formatted versions.
// Example: true becomes 'Yes'
function formatSpecValue(value) {
  if (value === null || value === undefined) return "—";

  if (typeof value === "boolean") {
    return value ? "Yes" : "No";
  }

  if (Array.isArray(value)) {
    return value.map(formatSpecValue).join(", ");
  }

  if (typeof value === "object") {
    return Object.entries(value)
      .map(
        ([key, item]) =>
          `${formatSpecLabel(key)}: ${formatSpecValue(item)}`
      )
      .join("; ");
  }

  return String(value);
}

export default function Product() {
  const { catalogKey } = useParams();

  const [product, setProduct] = useState(null);
  const [selectedVariantKey, setSelectedVariantKey] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Load the product whenever the catalog key changes.
  useEffect(() => {
    let active = true;

    // Reset the page.
    setLoading(true);
    setError("");
    setProduct(null);
    setSelectedVariantKey(null);

    // Get the new product.
    apiRequest(`/products/${encodeURIComponent(catalogKey)}`)
      .then((data) => {
        if (active) setProduct(data);
      })
      .catch((err) => {
        if (active) setError(err.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [catalogKey]);

  // Only include color variants with a photo folder.
  const colorVariants = (product?.variants ?? []).filter(
    (variant) => variant.color && variant.source_paths?.[0]
  );

  // Default to the first available color.
  const selectedVariant =
    colorVariants.find(
      (variant) => variant.variant_key === selectedVariantKey
    ) ??
    colorVariants[0] ??
    null;

  const imageFolder =
    selectedVariant?.source_paths?.[0] ??
    product?.source_paths?.[0];

  return (
    <div>
      <Navbar />

      {loading ? (
        <p>Loading...</p>
      ) : error ? (
        <ErrorPopup message={error} />
      ) : !product ? (
        <p>Product not found.</p>
      ) : (
        <main className="main-content product-page">
          <div className="product-details-container">
            <ProductViewer
              key={`${catalogKey}:${imageFolder ?? ""}`}
              imageFolder={imageFolder}
              productName={product.name}
            />

            <div className="product-info">
              <h1>{product.name}</h1>

              <section className="product-about">
                <p>{product.description}</p>
              </section>

              {/* Show color selection only for multiple colors. */}
              {colorVariants.length > 1 && (
                <fieldset className="product-color-selector">
                  <legend>
                    Color: <strong>{selectedVariant.color}</strong>
                  </legend>

                  <div className="product-color-options">
                    {colorVariants.map((variant) => (
                      <button
                        key={variant.variant_key}
                        type="button"
                        className="product-color-option"
                        aria-label={`Select ${variant.color}`}
                        aria-pressed={
                          selectedVariant.variant_key === variant.variant_key
                        }
                        onClick={() =>
                          setSelectedVariantKey(variant.variant_key)
                        }
                      >
                        <img
                          src={getThumbnailUrl(variant.source_paths[0])}
                          alt=""
                        />
                      </button>
                    ))}
                  </div>
                </fieldset>
              )}

              <section className="product-about">
                <h2>About this product</h2>
                <ul className="product-bullets">
                  {(product.bullet_points ?? []).map((bullet, index) => (
                    <li key={index}>{bullet}</li>
                  ))}
                </ul>
              </section>

              <section className="product-about">
                <h2 style={{marginBottom:"1.25rem"}}>Product Specifications</h2>

                <table className="product-specifications">
                  <tbody>
                    {Object.entries(product.specs ?? {}).map(
                      ([key, value]) => (
                        <tr key={key}>
                          <th scope="row">
                            {formatSpecLabel(key)}
                          </th>
                          <td>{formatSpecValue(value)}</td>
                        </tr>
                      )
                    )}
                  </tbody>
                </table>
              </section>
            </div>
          </div>

          <aside className="product-checkout-container">
            <h1>
              {new Intl.NumberFormat("en-US", {
                style: "currency",
                currency: "USD",
              }).format(product.price)}
            </h1>

            <AddToCartButton product={product} />
          </aside>
        </main>
      )}
    </div>
  );
}