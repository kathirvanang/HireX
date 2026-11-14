import { NavLink, Link, useNavigate } from "react-router-dom";
import { useState } from "react";
import { LayoutDashboard, LogOut } from "lucide-react";
import "./Navbar.css";

function Navbar() {
  const navigate = useNavigate();
  const [token, setToken] = useState(localStorage.getItem("token"));

  const handleLogout = () => {
    localStorage.removeItem("token");
    setToken(null);
    navigate("/login");
  };

  return (
    <header className="hirex-navbar">
      <Link to="/" className="navbar-logo">
        Hire<span>X</span>
      </Link>

      <nav className="navbar-links">
        <NavLink
          to="/"
          end
          className={({ isActive }) =>
            `navbar-link ${isActive ? "active" : ""}`
          }
        >
          Home
        </NavLink>

        {token && (
          <NavLink
            to="/dashboard"
            className={({ isActive }) =>
              `navbar-link ${isActive ? "active" : ""}`
            }
          >
            <LayoutDashboard size={16} />
            Dashboard
          </NavLink>
        )}

        {token ? (
          <button
            type="button"
            className="navbar-logout"
            onClick={handleLogout}
          >
            <LogOut size={16} />
            Logout
          </button>
        ) : (
          <>
            <NavLink to="/login" className="navbar-link">Login</NavLink>
            <NavLink to="/register" className="navbar-register">
              Register
            </NavLink>
          </>
        )}
      </nav>
    </header>
  );
}

export default Navbar;