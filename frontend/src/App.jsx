import React, { useEffect, useState } from "react";
import { Navigate, Route, Routes, useNavigate } from "react-router-dom";
import LandingPage from "./pages/LandingPage";
import PredictionPage from "./pages/PredictionPage";
import AdminDashboard from "./pages/AdminDashboard";
import AdminLoginPage from "./pages/AdminLoginPage";
import Navbar from "./components/Navbar";
import api, { fetchCurrentUser } from "./api";

const App = () => {
  const [accessToken, setAccessToken] = useState(localStorage.getItem("accessToken"));
  const [currentUser, setCurrentUser] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    if (accessToken) {
      fetchCurrentUser()
        .then((user) => setCurrentUser(user))
        .catch(() => {
          handleLogout();
        });

      // Auto-redirect if on root
      if (window.location.pathname === "/") {
        const isAdmin = localStorage.getItem("isAdmin") === "true";
        if (isAdmin) navigate("/admin-dashboard");
        else navigate("/predict");
      }
    }
  }, [accessToken]);

  const handleLoginSuccess = async (tokenResponse, isAdmin) => {
    setAccessToken(tokenResponse.access);

    // We already stored tokens and isAdmin in LandingPage/AdminLoginPage
    // Just need to update state and redirect

    try {
      // Fetch user to ensure valid token and get details if needed
      const user = await fetchCurrentUser();
      setCurrentUser(user);

      if (isAdmin) {
        navigate("/admin-dashboard");
      } else {
        navigate("/predict");
      }
    } catch {
      handleLogout();
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("accessToken");
    localStorage.removeItem("refreshToken");
    setAccessToken(null);
    setCurrentUser(null);
    navigate("/");
  };

  const ProtectedRoute = ({ children }) => {
    if (!accessToken) {
      return <Navigate to="/" replace />;
    }
    return children;
  };

  const AdminRoute = ({ children }) => {
    const token = localStorage.getItem("accessToken");
    const isAdmin = localStorage.getItem("isAdmin") === "true";

    if (!token) {
      return <Navigate to="/" replace />;
    }
    if (!isAdmin) {
      return <Navigate to="/predict" replace />;
    }
    return children;
  };

  return (
    <div className="app">
      <Navbar user={currentUser} onLogout={handleLogout} />
      <main className="app-main">
        <Routes>
          <Route
            path="/"
            element={<LandingPage onLoginSuccess={handleLoginSuccess} />}
          />
          <Route
            path="/predict"
            element={
              <ProtectedRoute>
                <PredictionPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin-dashboard"
            element={
              <AdminRoute>
                <AdminDashboard />
              </AdminRoute>
            }
          />
          <Route
            path="/admin-login"
            element={<AdminLoginPage />}
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </div>
  );
};

export default App;

