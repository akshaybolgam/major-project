import React, { useState, useEffect } from "react";
import { predictProfile, fetchReport } from "../api";

const initialFormState = {
  username: "",
  bio: "",
  tweets: "",
  followers: "",
  following: "",
  tweet_count: "",
  profile_image_flag: false,
  account_age_days: ""
};

const PredictionPage = () => {
  const [activeTab, setActiveTab] = useState("predict"); // 'predict' or 'history'
  const [form, setForm] = useState(initialFormState);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [history, setHistory] = useState([]);
  const [loadingHistory, setLoadingHistory] = useState(false);

  const loadHistory = async () => {
    setLoadingHistory(true);
    try {
      const data = await fetchReport();
      setHistory(data);
    } catch (err) {
      console.error("Failed to fetch history", err);
    } finally {
      setLoadingHistory(false);
    }
  };

  useEffect(() => {
    if (activeTab === "history") {
      loadHistory();
    }
  }, [activeTab]);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setForm({
      ...form,
      [name]: type === "checkbox" ? checked : value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const payload = {
        ...form,
        followers: parseInt(form.followers || "0", 10),
        following: parseInt(form.following || "0", 10),
        tweet_count: parseInt(form.tweet_count || "0", 10),
        account_age_days: parseInt(form.account_age_days || "0", 10)
      };
      const response = await predictProfile(payload);
      setResult(response);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Prediction failed. Please ensure the model is trained and try again."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="page">
      <h2>Profile Authenticity Prediction</h2>

      <div className="tabs" style={{ marginBottom: '2rem' }}>
        <button
          className={`tab ${activeTab === "predict" ? "active" : ""}`}
          onClick={() => setActiveTab("predict")}
        >
          New Prediction
        </button>
        <button
          className={`tab ${activeTab === "history" ? "active" : ""}`}
          onClick={() => setActiveTab("history")}
        >
          My History
        </button>
      </div>

      {activeTab === "predict" ? (
        <>
          <p className="page-subtitle">
            Enter profile information and recent activity to predict whether the account is
            likely Real or Fake.
          </p>

          {error && <div className="alert alert-error">{error}</div>}

          <div className="grid-2">
            <form className="form" onSubmit={handleSubmit}>
              <label>
                Profile Handle / Username
                <input
                  placeholder="e.g., john_doe_23"
                  type="text"
                  name="username"
                  value={form.username}
                  onChange={handleChange}
                  required
                />
              </label>

              <label>
                Profile Bio / Description
                <textarea
                  placeholder="Short description from the profile"
                  name="bio"
                  value={form.bio}
                  onChange={handleChange}
                  rows={3}
                />
              </label>

              <label>
                Recent Post Caption / Content
                <textarea
                  placeholder="Paste a recent post or caption"
                  name="tweets"
                  value={form.tweets}
                  onChange={handleChange}
                  rows={4}
                />
              </label>

              <div className="grid-2">
                <label>
                  Followers / Subscribers
                  <input
                    placeholder="e.g., 1250"
                    type="number"
                    name="followers"
                    value={form.followers}
                    onChange={handleChange}
                    min="0"
                  />
                </label>
                <label>
                  Following / Connections
                  <input
                    placeholder="e.g., 350"
                    type="number"
                    name="following"
                    value={form.following}
                    onChange={handleChange}
                    min="0"
                  />
                </label>
              </div>

              <div className="grid-2">
                <label>
                  Total Posts / Content Count
                  <input
                    placeholder="e.g., 420"
                    type="number"
                    name="tweet_count"
                    value={form.tweet_count}
                    onChange={handleChange}
                    min="0"
                  />
                </label>
                <label>
                  Account Age (Days)
                  <input
                    placeholder="e.g., 365"
                    type="number"
                    name="account_age_days"
                    value={form.account_age_days}
                    onChange={handleChange}
                    min="0"
                  />
                </label>
              </div>

              <label className="checkbox">
                <input
                  type="checkbox"
                  name="profile_image_flag"
                  checked={form.profile_image_flag}
                  onChange={handleChange}
                />
                Has profile image
              </label>

              <button className="btn btn-primary" type="submit" disabled={loading}>
                {loading ? "Predicting..." : "Predict Profile Authenticity"}
              </button>
            </form>

            <div className="card prediction-result">
              <h3>Prediction Result</h3>
              {!result && <p>No prediction yet. Submit the form to see results.</p>}
              {result && (
                <div className="prediction-output">
                  <p className="prediction-label">
                    Prediction:{" "}
                    <span
                      className={
                        result.prediction === "Fake" ? "text-fake" : "text-real"
                      }
                    >
                      {result.prediction.toUpperCase()}
                    </span>
                  </p>
                  <div className="prediction-probability">
                    Confidence Score:
                    <span className="font-mono" style={{ marginLeft: '0.5rem', color: 'var(--primary)' }}>
                      {(result.probability * 100).toFixed(1)}%
                    </span>
                  </div>
                  <p className="prediction-note">
                    Analysis based on NLP content scanning and behavioral graph metrics.
                  </p>
                </div>
              )}
            </div>
          </div>
        </>
      ) : (
        <div className="card table-card">
          <h3>My Prediction History</h3>
          {loadingHistory && <p>Loading history...</p>}
          {!loadingHistory && history.length === 0 && <p>No predictions found.</p>}
          {!loadingHistory && history.length > 0 && (
            <div className="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Username</th>
                    <th>Prediction</th>
                    <th>Confidence</th>
                    <th>Date</th>
                  </tr>
                </thead>
                <tbody>
                  {history.map((row) => (
                    <tr key={row.id}>
                      <td>#{row.id}</td>
                      <td className="font-mono">{row.username}</td>
                      <td>
                        <span
                          className={
                            row.prediction_label === "Fake"
                              ? "badge badge-danger"
                              : "badge badge-ok"
                          }
                        >
                          {row.prediction_label}
                        </span>
                      </td>
                      <td>{(row.probability * 100).toFixed(1)}%</td>
                      <td>{new Date(row.created_at).toLocaleDateString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </section>
  );
};

export default PredictionPage;

