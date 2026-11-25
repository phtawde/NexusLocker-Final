// Product card that displays a reusable product summary

import { Link } from "react-router-dom";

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
      </div>
    </article>
  );
}