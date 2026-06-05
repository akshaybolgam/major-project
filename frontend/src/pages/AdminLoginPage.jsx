import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { login, fetchCurrentUser } from "../api";

const AdminLoginPage = () => {
    const [form, setForm] = useState({ username: "admin", password: "admin123" });
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const navigate = useNavigate();

    const handleChange = (e) => {
        setForm({ ...form, [e.target.name]: e.target.value });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError("");

        try {
            // 1. Perform Login
            const tokenResponse = await login(form.username, form.password);
            localStorage.setItem("accessToken", tokenResponse.access);
            localStorage.setItem("refreshToken", tokenResponse.refresh);

            // Extract user info from response (custom serializer)
            // The response structure is { access: "...", refresh: "...", user: { ... } }
            // But wait, the standard TokenObtainPairView only returns access/refresh. 
            // Our CustomTokenObtainPairSerializer adds 'user' to the response data.
            // Let's verify if 'login' api function returns the whole data object.
            // Yes, api.js: return response.data;

            const userData = tokenResponse.user;
            const isAdmin = userData?.is_staff || userData?.is_superuser;

            localStorage.setItem("isAdmin", isAdmin);

            if (isAdmin) {
                // Force navigation/reload to ensure App picks up the new state if needed
                window.location.href = "/admin-dashboard";
            } else {
                setError("Access Denied. You do not have administrator privileges.");
                localStorage.removeItem("accessToken");
                localStorage.removeItem("refreshToken");
                localStorage.removeItem("isAdmin");
            }
        } catch (err) {
            console.error(err);
            setError("Login failed. Invalid credentials or server error.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <section className="landing" style={{ minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center" }}>
            <div className="card" style={{ maxWidth: "400px", width: "100%", padding: "2rem" }}>
                <h2 style={{ textAlign: "center", marginBottom: "1.5rem" }}>Admin Portal Login</h2>

                {error && <div className="alert alert-error">{error}</div>}

                <form className="form" onSubmit={handleSubmit}>
                    <label>
                        Username
                        <input
                            type="text"
                            name="username"
                            placeholder="Enter admin username"
                            value={form.username}
                            onChange={handleChange}
                            required
                        />
                    </label>
                    <label>
                        Password
                        <input
                            type="password"
                            name="password"
                            placeholder="Enter admin password"
                            value={form.password}
                            onChange={handleChange}
                            required
                        />
                    </label>
                    <button className="btn btn-primary" type="submit" disabled={loading} style={{ width: "100%" }}>
                        {loading ? "Verifying..." : "Login to Dashboard"}
                    </button>
                </form>

                <div style={{ marginTop: "1rem", textAlign: "center" }}>
                    <a href="/" style={{ color: "var(--text-secondary)", fontSize: "0.9rem" }}>
                        ← Back to Home
                    </a>
                </div>
            </div>
        </section>
    );
};

export default AdminLoginPage;
