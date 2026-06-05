import axios from "axios";

const api = axios.create({
  baseURL: "/api"
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("accessToken");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const login = async (username, password) => {
  const response = await api.post("/auth/login/", { username, password });
  return response.data;
};

export const register = async (username, email, password) => {
  const response = await api.post("/auth/register/", { username, email, password });
  return response.data;
};

export const fetchCurrentUser = async () => {
  const response = await api.get("/auth/me/");
  return response.data;
};

export const predictProfile = async (payload) => {
  const response = await api.post("/predict-profile/", payload);
  return response.data;
};

export const fetchStats = async () => {
  const response = await api.get("/stats/");
  return response.data;
};

export const fetchReport = async () => {
  const response = await api.get("/report/");
  return response.data;
};

export const triggerTraining = async () => {
  const response = await api.post("/train-model/");
  return response.data;
};

export const fetchMetricsAndImportances = async () => {
  const response = await api.get("/report/metrics/");
  return response.data;
};

export const downloadReportCsv = async () => {
  const response = await api.get("/report/download/csv/", {
    responseType: "blob", // Important for binary data
  });
  // Create a blob link to download
  const url = window.URL.createObjectURL(new Blob([response.data]));
  const link = document.createElement("a");
  link.href = url;
  link.setAttribute("download", "predictions_report.csv");
  document.body.appendChild(link);
  link.click();
  link.remove();
};


export const fetchDashboard = async () => {
  const response = await api.get("/dashboard/");
  return response.data;
};
export default api;

