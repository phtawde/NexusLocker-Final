// File: Home.jsx
// Description: Initial page that users will visit and go back to when clicking
//              the logo. Features hero and newest added products.
// Author: Prashant Tawde

import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import ErrorPopup from "../components/ErrorPopup";
import Navbar from "../components/Navbar";
import ProductCard from "../components/ProductCard";
import ProductHero from "../components/ProductHero";
import { bannerSlides } from "../data/bannerSlides.js";
import { apiRequest } from "../services/api.js";
import "../App.css";

export default function Home() {
  const [latestProducts, setLatestProducts] = useState([]);
  const [latestError, setLatestError] = useState("");

  useEffect(() => {
    let active = true;

    apiRequest("/products/featured")
      .then((products) => {
        if (active) setLatestProducts(products);
      })
      .catch((error) => {
        if (active) setLatestError(error.message);
      });

    return () => {
      active = false;
    };
  }, []);

  return (
    <div>
      <Navbar />

      <div className="home-page">
        <ProductHero slides={bannerSlides} />

        <div className="home-section-heading">
          <h2>Find your next upgrade</h2>
          <Link to="/products">View All Products →</Link>
        </div>

        <ErrorPopup message={latestError} />

        {latestProducts.length > 0 && (
          <section aria-labelledby="latest-products-title">
            <h2 id="latest-products-title">Latest Products</h2>
            <div className="home-latest-row">
              {latestProducts.map((product) => (
                <ProductCard key={product.id} product={product} />
              ))}
            </div>
          </section>
        )}
      </div>
    </div>
  );
}