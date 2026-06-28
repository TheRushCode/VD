import axios from "axios";

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  "https://video-downloader-api-30ko.onrender.com/api";

export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000,
  headers: {
    "Content-Type": "application/json",
  },
});

export function fileUrl(downloadId) {
  return `${API_BASE_URL}/file/${downloadId}`;
}

export function progressStreamUrl(downloadId) {
  return `${API_BASE_URL}/progress/${downloadId}?stream=1`;
}

export function getApiError(error) {
  return error?.response?.data?.error || error?.message || "Something went wrong. Please try again.";
}
