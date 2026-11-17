import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import ProductViewer from "../components/ProductViewer";
import Navbar from "../components/Navbar";
import { apiRequest } from "../services/api.js";

export default function Product() {
  const { id } = useParams();

  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    setLoading(true);
    setError("");
    setProduct(null);

    apiRequest(`/products/${id}`)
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
  }, [id]);

  return (
    <div>
      <Navbar />

      {loading ? (
        <p>Loading...</p>
      ) : error ? (
        <p>Error: {error}</p>
      ) : !product ? (
        <p>Product not found.</p>
      ) : (
        <main className="main-content product-page">
          <ProductViewer product={product} />

          <aside className="product-checkout-container">
            <h1>
              {new Intl.NumberFormat("en-US", {
                style: "currency",
                currency: "USD",
              }).format(product.price)}
            </h1>
          </aside>
        </main>
      )}
    </div>
  );
}