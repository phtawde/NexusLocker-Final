// File: Header.jsx
// Description: React component that is shown in place of the navbar
//              on the login and registration pages.
// Author: Prashant Tawde


import { Link } from "react-router-dom";
import "../App.css";
import logo from "../assets/logo.png";

export default function Header() {
  return (
    <div className="header">
        <Link to="/" className="logo-container">
          <img className="logo" src={logo} alt="Logo" />
        </Link>
    </div>
  );
}