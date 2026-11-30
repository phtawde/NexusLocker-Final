// File: Home.jsx
// Description: Initial page that users will visit and go back to when clicking
//              the logo. Features hero and newest added products.
// Author: Prashant Tawde

import { Link } from "react-router-dom";
import Navbar from "../components/Navbar";
import ProductHero from "../components/ProductHero";
import { bannerSlides } from "../data/bannerSlides.js";
import "../App.css";

export default function Home() {
  return (
    <div>
      <Navbar />

      <div className="home-page">
        <ProductHero slides={bannerSlides} />

        <div className="home-section-heading">
          <h2>Find your next upgrade</h2>
          <Link to="/products">View All Products →</Link>
        </div>
      </div>
    </div>
  );
}
