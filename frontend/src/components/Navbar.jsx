import React from "react";
import { Link, useLocation } from "react-router-dom";

const Navbar = ({ user, onLogout }) => {
  const location = useLocation();

  return (
    <header className="navbar">
      <Link to="/" className="navbar-logo">
        🛡️ CyberGuard
      </Link>

      <nav className="navbar-center">
        {user && (
          <Link
            to="/predict"
            className={`nav-link ${location.pathname === "/predict" ? "active" : ""}`}
          >
            Prediction Engine
          </Link>
        )}
        {user?.is_staff && (
          <Link
            to="/admin-dashboard"
            className={`nav-link ${location.pathname === "/admin-dashboard" ? "active" : ""}`}
          >
            Admin Control
          </Link>
        )}
      </nav>

      <div className="navbar-right">
        {user ? (
          <>
            <span className="navbar-user">@{user.username}</span>
            <button className="btn btn-secondary" onClick={onLogout}>
              Logout
            </button>
          </>
        ) : (
          null
        )}
      </div>
    </header >
  );
};

export default Navbar;

