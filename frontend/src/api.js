import axios from "axios";

const BASE_URL = "http://127.0.0.1:8000/api";

// One shared client for every page
export const api = axios.create({ baseURL: BASE_URL });

// Adds the saved access token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// If a request fails with 401 (expired token), renew the token and retry once
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    const refresh = localStorage.getItem("refresh_token");

    // Stop if this isn't an expired-token error, the retry already happened,
    // or there's no refresh token, or the failing request was a login
    if (
      error.response?.status !== 401 ||
      original._retry ||
      !refresh ||
      original.url.includes("/token/")
    ) {
      return Promise.reject(error);
    }

    original._retry = true;
    try {
      // Plain axios here, not `api`, so this call doesn't trigger the interceptor again
      const { data } = await axios.post(`${BASE_URL}/token/refresh/`, { refresh });
      localStorage.setItem("access_token", data.access);
      original.headers.Authorization = `Bearer ${data.access}`;
      return api(original);
    } catch {
      // The refresh token has expired too, so the user must log in again
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
      window.location.href = "/login";
      return Promise.reject(error);
    }
  }
);