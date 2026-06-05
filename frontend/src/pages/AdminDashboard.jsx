import React, { useEffect, useState } from "react";
import { fetchDashboard, fetchReport } from "../api";

const AdminDashboard = () => {
  const [data, setData] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadData = async () => {
    try {
      setLoading(true);
      setError("");
      // Fetch Dashboard Data (Metrics + Graphs) and Prediction History
      const [dashboardData, historyData] = await Promise.all([
        fetchDashboard(),
        fetchReport()
      ]);
      setData(dashboardData);
      setHistory(historyData);
    } catch (err) {
      console.error(err);
      setError("Failed to load dashboard data. Ensure backend is running and you are logged in as admin.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  if (loading) return (
    <section className="page admin-dashboard">
      <div style={{ textAlign: "center", marginTop: "2rem" }}>
        <div className="spinner"></div>
        <p>Loading Dashboard...</p>
      </div>
    </section>
  );

  if (error) return (
    <section className="page admin-dashboard">
      <div className="alert alert-error">{error}</div>
    </section>
  );

  if (!data) return null;

  return (
    <section className="page admin-dashboard">
      <h2>Admin Dashboard</h2>


      {/* Metrics Section */}
      <div className="stats-cards">
        <div className="card stat-card">
          <h3>Accuracy</h3>
          <p>{(data.accuracy * 100).toFixed(1)}%</p>
        </div>
        <div className="card stat-card">
          <h3>F1 Score</h3>
          <p>{(data.f1_score * 100).toFixed(1)}%</p>
        </div>
        <div className="card stat-card">
          <h3>Precision</h3>
          <p>{(data.precision * 100).toFixed(1)}%</p>
        </div>
        <div className="card stat-card">
          <h3>Recall</h3>
          <p>{(data.recall * 100).toFixed(1)}%</p>
        </div>
        <div className="card stat-card">
          <h3>Total Predictions</h3>
          <p>{data.total_predictions}</p>
        </div>
        <div className="card stat-card">
          <h3>Detected</h3>
          <p className="text-sm">Real: {data.real_detected} | Fake: {data.fake_detected}</p>
        </div>
      </div>

      {/* Graphs Section */}
      <div className="charts-column">
        {data.graphs.model_comparison && (
          <div className="card chart-card">
            <h3>Model Comparison</h3>
            <p className="chart-description">
              Compares accuracy and F1-score across different machine learning algorithms.
            </p>
            <img
              src={`data:image/png;base64,${data.graphs.model_comparison}`}
              alt="Model Comparison"
            />
          </div>
        )}
        {data.graphs.confusion_matrix && (
          <div className="card chart-card">
            <h3>Confusion Matrix</h3>
            <p className="chart-description">
              Shows the number of correct and incorrect predictions for each class (Real vs Fake).
            </p>
            <img
              src={`data:image/png;base64,${data.graphs.confusion_matrix}`}
              alt="Confusion Matrix"
            />
          </div>
        )}
        {data.graphs.feature_importance && (
          <div className="card chart-card">
            <h3>Feature Importance</h3>
            <p className="chart-description">
              Ranks the most influential features used by the model to detect fake profiles.
            </p>
            <img
              src={`data:image/png;base64,${data.graphs.feature_importance}`}
              alt="Feature Importance"
            />
          </div>
        )}
        {data.graphs.correlation_heatmap && (
          <div className="card chart-card">
            <h3>Correlation Heatmap</h3>
            <p className="chart-description">
              Displays statistical relationships between different profile features.
            </p>
            <img
              src={`data:image/png;base64,${data.graphs.correlation_heatmap}`}
              alt="Correlation Heatmap"
            />
          </div>
        )}
        {data.graphs.class_distribution && (
          <div className="card chart-card">
            <h3>Class Distribution</h3>
            <p className="chart-description">
              Shows the proportion of Real vs Fake profiles in the training dataset.
            </p>
            <img
              src={`data:image/png;base64,${data.graphs.class_distribution}`}
              alt="Class Distribution"
            />
          </div>
        )}
        {data.graphs.feature_averages && (
          <div className="card chart-card">
            <h3>Feature Averages (Real vs Fake)</h3>
            <p className="chart-description">
              Compares the average values of key profile metrics between Real and Fake accounts (log scale).
            </p>
            <img
              src={`data:image/png;base64,${data.graphs.feature_averages}`}
              alt="Feature Averages"
            />
          </div>
        )}
      </div>

      {/* History Section */}
      <div className="card table-card">
        <h3>Recent Predictions</h3>
        {history.length === 0 ? (
          <p>No predictions yet.</p>
        ) : (
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>User</th>
                  <th>Prediction</th>
                  <th>Confidence</th>
                  <th>Date</th>
                </tr>
              </thead>
              <tbody>
                {history.slice(0, 10).map((row) => (
                  <tr key={row.id}>
                    <td className="font-mono">{row.username}</td>
                    <td>
                      <span className={row.prediction_label === "Fake" ? "badge badge-danger" : "badge badge-ok"}>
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
    </section>
  );
};

export default AdminDashboard;
