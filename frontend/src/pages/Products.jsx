// File: Products.jsx
// Description: React page for viewing all products available in the catalog.
// Author: Prashant Tawde

import ErrorPopup from "../components/ErrorPopup";
import { useEffect, useState } from "react";
import { apiRequest } from "../services/api.js";
import Navbar from "../components/Navbar";
import ProductCard from "../components/ProductCard";

// App.jsx routes "nexuslocker.com/products" to the Products function

export default function Products() {

  // Link UI variables to JSX variables with useState, so that the UI
  // will update when the JSX variable is updated.

  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Execute sequence of events when page is requested

  useEffect(() => {
    let active = true;

    apiRequest("/products")
      .then((data) => {
        if (active) setProducts(data);
      })
      .catch((err) => {
        if (active) setError(err.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    // Ignore request results after leaving the page.

    return () => {
      active = false;
    };
  }, []);


  // UI code block

  return (
    <section className="products-page">
      <Navbar />
      {/*

        Conditional rendering using ternary expressions

        {Case 1 ? (
          do something
        ): Case 2 ? (
          do something
        ): Case 3 ? (
          do something
        ) : (
          else
        )}

        Below we use ternary expressions to write different things to the
        UI depending on the status of the request.

      */}

      {loading ? (
        <p>Loading products...</p>
      ) : error ? (
        <ErrorPopup message={error} />
      ) : products.length === 0 ? (
        <p>No products available.</p>
      ) : (
        <div className="main-content">
          <div className="product-container">
            <h1>All Products</h1>
            <div className="product-grid">
              {products.map((product) => (
                <ProductCard key={product.id} product={product} />
              ))}
            </div>
          </div>
        </div>
      )}
    </section>
  );
}