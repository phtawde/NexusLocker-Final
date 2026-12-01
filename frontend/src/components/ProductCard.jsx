// File: ProductCard.jsx
// Description: React component that displays a product's thumbnail, name,
//              and price in a compact card to be used on navigation pages.
// Author: Prashant Tawde

import { Link } from "react-router-dom";
import AddToCartButton from "./AddToCartButton";

export default function ProductCard({ product }) {
  if (!product) return null;

  const imageFolder =
    product.variants?.[0]?.source_paths?.[0] ??
    product.source_paths?.[0];

  const imageLink = imageFolder
    ? `/assets/product_photos/${encodeURIComponent(imageFolder)}/thumbnail.jpg`
    : null;

  return (
    <article className="product-card">
      <div className="card-content">
        <Link to={`/products/${encodeURIComponent(product.catalog_key)}`}>
          <div className="card-image">
            {imageLink ? (
              <img
                src={imageLink}
                alt={product.name}
                loading="lazy"
              />
            ) : (
              <span>No image available</span>
            )}
          </div>

          <div className="card-details">
            <p>{product.name}</p>
            <h3>${Number(product.price).toFixed(2)}</h3>
          </div>
        </Link>

        <AddToCartButton product={product} />
      </div>
    </article>
  );
}