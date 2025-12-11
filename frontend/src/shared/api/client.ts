// File: src/shared/api/client.ts
import axios from "axios";

const API_URL = (import.meta.env.VITE_API_URL as string) ?? "http://127.0.0.1:8000";

const client = axios.create({
    baseURL: API_URL,
    headers: {
        "Content-Type": "application/json",
    },
});

client.interceptors.request.use((config) => {
    const token = localStorage.getItem("access_token");
    if (token && config.headers) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

client.interceptors.response.use(
    (res) => res,
    (error) => {
        if (error.response?.status === 401) {
            localStorage.removeItem("access_token");
        }
        return Promise.reject(error);
    }
);

export default client;

export type User = {
    id: string;
    name: string;
    role: string;
};

export async function getCurrentUser(): Promise<User | null> {
    try {
        const res = await client.get("/me");
        return res.data as User;
    } catch {
        return null;
    }
}

export async function getUserById(id: string): Promise<User | null> {
    try {
        const res = await client.get(`/users/${id}`);
        return res.data as User;
    } catch {
        return null;
    }
}
