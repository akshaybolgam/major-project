import React, { useState } from "react";
import { login, register } from "../api";

const LandingPage = ({ onLoginSuccess }) => {
  const [activeTab, setActiveTab] = useState("login");
  const [loginForm, setLoginForm] = useState({ username: "", password: "" });
  const [registerForm, setRegisterForm] = useState({
    username: "",
    email: "",
    password: "",
    confirmPassword: ""
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const handleLoginChange = (e) => {
    setLoginForm({ ...loginForm, [e.target.name]: e.target.value });
  };

  const handleRegisterChange = (e) => {
    setRegisterForm({ ...registerForm, [e.target.name]: e.target.value });
  };

  const handleLoginSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setMessage("");
    try {
      const tokenResponse = await login(loginForm.username, loginForm.password);

      localStorage.setItem("accessToken", tokenResponse.access);
      localStorage.setItem("refreshToken", tokenResponse.refresh);

      const userData = tokenResponse.user;
      const isAdmin = userData?.is_staff || userData?.is_superuser;
      localStorage.setItem("isAdmin", isAdmin);

      onLoginSuccess(tokenResponse, isAdmin);
    } catch (err) {
      setError(err.response?.data?.detail || "Login failed. Please check credentials.");
    } finally {
      setLoading(false);
    }
  };

  const handleRegisterSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setMessage("");

    // Validate password strength
    const passwordRegex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$/;
    if (!passwordRegex.test(registerForm.password)) {
      setError("Password does not meet strength requirements.");
      setLoading(false);
      return;
    }

    // Validate password match
    if (registerForm.password !== registerForm.confirmPassword) {
      setError("Passwords do not match.");
      setLoading(false);
      return;
    }

    try {
      await register(
        registerForm.username,
        registerForm.email,
        registerForm.password
      );
      setMessage("Registration successful. You can now log in.");
      setActiveTab("login");
    } catch (err) {
      setError("Registration failed. Please try a different username or email.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="landing">
      <div className="landing-hero">
        <h1>
          Secure Your Network <br />
          <span className="highlight">Detect Fake Profiles</span>
        </h1>
        <p>
          Deploy advanced <strong>Machine Learning</strong> and <strong>Natural Language Processing</strong> to identify malicious bots, imposters, and social engineering attacks in real-time.
        </p>
        <ul className="landing-features">
          <li>🛡️ <strong>Behavioral Analysis:</strong> Tweet frequency, account age, and follower ratios.</li>
          <li>🧠 <strong>NLP Engine:</strong> Sentiment and linguistic pattern detection.</li>
          <li>🕸️ <strong>Graph Metrics:</strong> Centrality and clustering coefficient analysis.</li>
        </ul>
      </div>
      <div className="landing-auth">
        <div className="tabs">
          <button
            className={activeTab === "login" ? "tab active" : "tab"}
            onClick={() => setActiveTab("login")}
          >
            Login
          </button>
          <button
            className={activeTab === "register" ? "tab active" : "tab"}
            onClick={() => setActiveTab("register")}
          >
            Register
          </button>
        </div>
        {error && <div className="alert alert-error">{error}</div>}
        {message && <div className="alert alert-success">{message}</div>}

        {activeTab === "login" ? (
          <form className="form" onSubmit={handleLoginSubmit}>
            <label>
              Username
              <input
                type="text"
                name="username"
                placeholder="Enter your username"
                value={loginForm.username}
                onChange={handleLoginChange}
                required
              />
            </label>
            <label>
              Password
              <input
                type="password"
                name="password"
                placeholder="Enter your password"
                value={loginForm.password}
                onChange={handleLoginChange}
                required
              />
            </label>
            <button className="btn btn-primary" type="submit" disabled={loading}>
              {loading ? "Logging in..." : "Login"}
            </button>
          </form>
        ) : (
          <form className="form" onSubmit={handleRegisterSubmit}>
            <label>
              Username
              <input
                type="text"
                name="username"
                placeholder="Choose a username"
                value={registerForm.username}
                onChange={handleRegisterChange}
                required
              />
            </label>
            <label>
              Email
              <input
                type="email"
                name="email"
                placeholder="Enter your email address"
                value={registerForm.email}
                onChange={handleRegisterChange}
              />
            </label>
            <label>
              Password
              <input
                type="password"
                name="password"
                placeholder="Create a strong password"
                value={registerForm.password}
                onChange={handleRegisterChange}
                required
              />
              {registerForm.password && !/^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$/.test(registerForm.password) && (
                <div style={{ color: 'var(--error)', fontSize: '0.8rem', marginTop: '0.25rem' }}>
                  Password must be at least 8 characters and include an uppercase letter, lowercase letter, and a number.
                </div>
              )}
            </label>
            <label>
              Confirm Password
              <input
                type="password"
                name="confirmPassword"
                placeholder="Re-enter your password"
                value={registerForm.confirmPassword}
                onChange={handleRegisterChange}
                required
              />
              {registerForm.confirmPassword && registerForm.password !== registerForm.confirmPassword && (
                <div style={{ color: 'var(--error)', fontSize: '0.8rem', marginTop: '0.25rem' }}>
                  Passwords do not match.
                </div>
              )}
            </label>
            <button className="btn btn-primary" type="submit" disabled={loading}>
              {loading ? "Registering..." : "Register"}
            </button>
          </form>
        )}
      </div>
    </section>
  );
};

export default LandingPage;

