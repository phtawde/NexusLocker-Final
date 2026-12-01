// File: Navbar.jsx
// Description: Navbar component containing the search bar, nav buttons,
//              and logo home button. Attached to every page except login pages.
// Author: Prashant Tawde

import ErrorPopup from "./ErrorPopup";
import { useEffect, useId, useRef, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { apiRequest } from "../services/api.js";
import "../App.css";
import logo from "../assets/logo.png";
import UserCircle from "../assets/user-circle.svg";
import cart from "../assets/cart.svg";
import box from "../assets/box-iso.svg";

export default function Navbar() {
  const [searchQuery, setSearchQuery] = useState("");
  const [user, setUser] = useState(null);
  const [authError, setAuthError] = useState("");
  const [loggingOut, setLoggingOut] = useState(false);
  const [accountOpen, setAccountOpen] = useState(false);
  const accountArea = useRef(null);
  const accountButton = useRef(null);
  const accountPopupId = useId();

  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    let active = true;

    async function checkSession() {

      // Check which user is signed in

      try {
        const data = await apiRequest("/auth/me");

        if (active) {
          setUser(data.user);
          setAuthError("");
        }
      } catch (error) {
        if (active) {
          setAuthError(error.message);
        }
      }
    }

    checkSession();

    return () => {
      active = false;
    };
  }, [location.pathname]);

  useEffect(() => {
    if (!accountOpen) return;

    function closeOnOutsideClick(event) {
      if (!accountArea.current?.contains(event.target)) {
        setAccountOpen(false);
      }
    }

    document.addEventListener("pointerdown", closeOnOutsideClick);
    return () => document.removeEventListener("pointerdown", closeOnOutsideClick);
  }, [accountOpen]);

  function handleAccountKeyDown(event) {
    if (event.key === "Escape" && accountOpen) {
      event.preventDefault();
      setAccountOpen(false);
      accountButton.current?.focus();
    }
  }

  function handleAccountBlur(event) {
    if (event.relatedTarget && !event.currentTarget.contains(event.relatedTarget)) {
      setAccountOpen(false);
    }
  }

  const handleSearchSubmit = (event) => {

    // Call backend search function when search is submitted

    event.preventDefault();

    const query = searchQuery.trim();

    if (!query) return;

    navigate(`/search?q=${encodeURIComponent(query)}`);
  };

  async function handleLogout() {

    // Log user out

    setAuthError("");
    setLoggingOut(true);

    try {
      await apiRequest("/auth/logout", null, "POST");
      setAccountOpen(false);
      setUser(null);
      navigate("/");
    } catch (error) {
      setAuthError(error.message);
    } finally {
      setLoggingOut(false);
    }
  }

  const firstName = user?.firstName;

  return (
    <div className="navbar-container">
      <div className="navbar-content">
        <Link to="/" className="logo-container">
          <img className="logo" src={logo} alt="Logo" />
        </Link>

        <form
          onSubmit={handleSearchSubmit}
          className="search-container"
        >
          <input
            id="search"
            type="search"
            placeholder="Search..."
            className="search-bar"
            value={searchQuery}
            onChange={(event) => setSearchQuery(event.target.value)}
          />
        </form>

        <div className="nav-cluster">
          {user ? (
            <div
              className="account-control"
              ref={accountArea}
              onBlur={handleAccountBlur}
              onKeyDown={handleAccountKeyDown}
            >
              <button
                type="button"
                className="nav-link account-trigger"
                ref={accountButton}
                aria-expanded={accountOpen}
                aria-controls={accountPopupId}
                onClick={() => setAccountOpen((open) => !open)}
              >
                <img src={UserCircle} alt="" />
                <div>
                  <p>Account</p>
                  <h3>{firstName || "Signed In"}</h3>
                </div>
              </button>
              <div className="account-popup" id={accountPopupId} hidden={!accountOpen}>
                {user.isAdmin === true && (
                  <Link
                    to="/admin"
                    className="account-menu-item"
                    onClick={() => setAccountOpen(false)}
                  >
                    Admin Settings
                  </Link>
                )}
                <button
                  type="button"
                  className="account-menu-item"
                  onClick={handleLogout}
                  disabled={loggingOut}
                >
                  {loggingOut ? "Signing Out..." : "Sign Out"}
                </button>
              </div>
            </div>
          ) : (
            <Link to="/login" className="nav-link">
              <img src={UserCircle} alt="" />
              <div>
                <p>Account</p>
                <h3>Sign In</h3>
              </div>
            </Link>
          )}

          <Link to="/orders" className="nav-link">
            <img src={box} alt="" />
            <div>
              <p>Returns &amp;</p>
              <h3>Orders</h3>
            </div>
          </Link>

          <Link to="/cart" className="nav-link">
            <img src={cart} alt="Shopping cart" />
          </Link>
        </div>
      </div>

      <ErrorPopup message={authError} />
    </div>
  );
}