import axios from "axios"

export const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000",
  withCredentials: true,
  timeout: 30_000,
})

api.interceptors.request.use((config) => {
  config.headers["X-Request-ID"] = crypto.randomUUID()

  // The current API issues bearer tokens. Keep the token for this browser session.
  if (typeof window !== "undefined") {
    const token = window.sessionStorage.getItem("opspilot_access_token")
    if (token) config.headers.Authorization = `Bearer ${token}`
  }

  return config
})
