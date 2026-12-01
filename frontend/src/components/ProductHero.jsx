// File: ProductHero.jsx
// Description: Rotating hero section that displays the products in bannerSlides.js
//              and links them to their product pages
// Author: Prashant Tawde

import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

function publicUrl(path) {
  const encodedPath = path.replace(/^\//, "").split("/").map(encodeURIComponent).join("/");
  return `${import.meta.env.BASE_URL}${encodedPath}`;
}

export default function ProductHero({ slides }) {
  const [index, setIndex] = useState(0);
  const [hovering, setHovering] = useState(false);
  const [focused, setFocused] = useState(false);
  const [reducedMotion, setReducedMotion] = useState(
    () => window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );

  // Disable automatic rotation when the visitor requests reduced motion.
  useEffect(() => {
    const media = window.matchMedia("(prefers-reduced-motion: reduce)");
    const update = () => setReducedMotion(media.matches);
    media.addEventListener("change", update);
    return () => media.removeEventListener("change", update);
  }, []);

  const stopped = hovering || focused || reducedMotion;

  // Stop the timer while interacting with the banner or its controls.
  useEffect(() => {
    if (stopped || slides.length < 2) return;
    const timer = window.setInterval(
      () => setIndex(current => (current + 1) % slides.length),
      6000,
    );
    return () => window.clearInterval(timer);
  }, [stopped, slides.length]);

  if (!slides.length) return null;
  const currentIndex = index % slides.length;
  const slide = slides[currentIndex];

  return (
    <section className="home-hero" aria-label="Featured products"
      aria-roledescription="carousel"
      onMouseEnter={() => setHovering(true)}
      onMouseLeave={() => setHovering(false)}
      onFocus={() => setFocused(true)}
      onBlur={event => {
        if (!event.currentTarget.contains(event.relatedTarget)) setFocused(false);
      }}>
      <Link className="home-hero-slide"
        to={`/products/${encodeURIComponent(slide.catalog_key)}`}>
        <img key={slide.image} className="home-banner-image"
          src={publicUrl(slide.image)}
          alt={slide.alt_text || `View ${slide.catalog_key}`}
          width="1920" height="1000" />
        {slide.title && (
          <span className="home-banner-title">{slide.title}</span>
        )}
      </Link>

      {slides.length > 1 && (
        <>
          <button
            type="button"
            className="home-banner-arrow home-banner-arrow-left"
            aria-label="Previous banner"
            onClick={() =>
              setIndex((currentIndex - 1 + slides.length) % slides.length)
            }
          >
            <span aria-hidden="true">‹</span>
          </button>
          <button
            type="button"
            className="home-banner-arrow home-banner-arrow-right"
            aria-label="Next banner"
            onClick={() => setIndex((currentIndex + 1) % slides.length)}
          >
            <span aria-hidden="true">›</span>
          </button>
        </>
      )}
    </section>
  );
}
