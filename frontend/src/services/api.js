
import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8001",
  withCredentials: true,
});

// Set JSON content type for normal requests.
// For FormData, remove it so the browser sets
// multipart/form-data with the correct boundary.
api.interceptors.request.use((config) => {
  if (config.data instanceof FormData) {
    delete config.headers["Content-Type"];
  } else {
    config.headers["Content-Type"] = "application/json";
  }

  return config;
});

export default api;
