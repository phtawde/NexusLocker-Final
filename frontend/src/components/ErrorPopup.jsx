// File: ErrorPopup.jsx
// Description: Show a dismissible error message that closes automatically.
// Author: NexusLocker project team (individual author unlisted)

import { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import "../styles/ErrorPopup.css";

function Popup({ message }) {
  const [dismissed, setDismissed] = useState(false);

  useEffect(() => {
    if (dismissed) return;

    const timer = setTimeout(() => setDismissed(true), 6000);
    return () => clearTimeout(timer);
  }, [dismissed]);

  if (dismissed) return null;

  return createPortal(
    <div className="error-popup">
      <p role="alert">{message}</p>
      <button type="button" aria-label="Dismiss error" onClick={() => setDismissed(true)}>
        ×
      </button>
    </div>,
    document.body,
  );
}

export default function ErrorPopup({ message }) {
  return message ? <Popup key={message} message={message} /> : null;
}
