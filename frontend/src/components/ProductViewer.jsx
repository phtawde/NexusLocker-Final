// File: ProductViewer.jsx
// Description: React component that displays product photos in a frame
//              with options to switch between all other photos.
// Author: Prashant Tawde

import { useState } from "react";

// Get product images at build time.
const imageFiles = Object.keys(
  import.meta.glob([
    "/public/assets/product_photos/*/*.jpg",
    "!/public/assets/product_photos/*/thumbnail.jpg",
  ])
);

export default function ProductViewer({ imageFolder, productName }) {
  const [selectedImage, setSelectedImage] = useState(null);

  const folder = `/public/assets/product_photos/${imageFolder}/`;

  // Build urls for current product's images.
  const images = imageFolder
    ? imageFiles
        .filter((path) => path.startsWith(folder))
        .sort((a, b) => a.localeCompare(b, undefined, { numeric: true }))
        .map((path) => {
          const relativePath = path
            .slice("/public/".length)
            .split("/")
            .map(encodeURIComponent)
            .join("/");

          return `${import.meta.env.BASE_URL}${relativePath}`;
        })
    : [];


  // Get image to be displayed in the main window.
  const currentImage = images.includes(selectedImage)
    ? selectedImage
    : images[0] ?? null;

  return (
    <div className="product-photos">
      <div className="preview-window">
        {currentImage ? (
          <img src={currentImage} alt={productName} />
        ) : (
          <p>No images available.</p>
        )}
      </div>

      <div className="photo-selector">
        {images.map((image, index) => (
          <button
            key={image}
            type="button"
            className="photo-thumbnail"
            aria-label={`View photo ${index + 1} of ${productName}`}
            aria-pressed={currentImage === image}
            onMouseEnter={() => setSelectedImage(image)}
            onFocus={() => setSelectedImage(image)}
            onClick={() => setSelectedImage(image)}
          >
            <img src={image} alt="" />
          </button>
        ))}
      </div>
    </div>
  );
}