// File: src/api/client.ts
import axios from "axios";

const API_URL = (import.meta.env.VITE_API_URL as string) ?? "http://127.0.0.1:8000";

const client = axios.create({
  baseURL: API_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Request: добавляем Authorization если есть токен
client.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response: глобальная обработка ошибок (пример: авто-логаут на 401)
client.interceptors.response.use(
  (res) => res,
  (error) => {
    if (error.response?.status === 401) {
      // простая реакция: очистить токен и редирект можно здесь или в месте вызова
      localStorage.removeItem("access_token");
      // Можно отправить событие или использовать navigation из контекста
    }
    return Promise.reject(error);
  }
);

export default client;
