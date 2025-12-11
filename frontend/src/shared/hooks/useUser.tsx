import React, { createContext, useContext, useState, useEffect } from "react";
import client from '../../features/auth/api/client';

export type User = {
    id: string;
    name?: string;
    phone?: string;
    role?: string;
};

type Context = {
    user: User | null;
    setUser: (u: User | null) => void;
    update: (patch: Partial<User>) => Promise<void>;
    logout: () => void;
    initialized: boolean;
};

const initialUser = (() => {
    try {
        const raw = localStorage.getItem("app_user");
        return raw ? (JSON.parse(raw) as User) : null;
    } catch {
        return null;
    }
})();

const noopAsync = async () => {};
const noop = () => {};

const UserContext = createContext<Context>({
    user: initialUser,
    setUser: () => {},
    update: noopAsync,
    logout: noop,
    initialized: false,
});

export function UserProvider({ children }: { children: React.ReactNode }) {
    const [user, setUserState] = useState<User | null>(initialUser);
    const [initialized, setInitialized] = useState(false);

    useEffect(() => {
        const token = localStorage.getItem('access_token');
        if (!token) {
            // нет токена — считаем, что инициализация завершена
            setInitialized(true);
            return;
        }
        // Попробуем получить актуального пользователя с бэка
        (async () => {
            try {
                const res = await client.get('/api/auth/me');
                const data = res.data;
                if (data) {
                    setUserState(data as User);
                    localStorage.setItem('app_user', JSON.stringify(data));
                }
            } catch (err: any) {
                if (err?.response?.status === 401) {
                    localStorage.removeItem('access_token');
                    localStorage.removeItem('app_user');
                    setUserState(null);
                }
                // иначе — просто молча продолжаем с тем, что есть в localStorage
            } finally {
                setInitialized(true);
            }
        })();
    }, []);

    const setUser = (u: User | null) => {
        if (u) localStorage.setItem("app_user", JSON.stringify(u));
        else localStorage.removeItem("app_user");
        setUserState(u);
    };

    const update = async (patch: Partial<User>) => {
        // Здесь можно добавить вызов API для обновления профиля.
        // Пока просто сливаем локально и сохраняем в localStorage.
        setUserState((prev) => {
            const next = prev ? { ...prev, ...patch } : (patch.id ? (patch as User) : null);
            if (next) localStorage.setItem("app_user", JSON.stringify(next));
            else localStorage.removeItem("app_user");
            return next;
        });
    };

    const logout = () => {
        localStorage.removeItem("access_token");
        localStorage.removeItem("app_user");
        setUserState(null);
    };

    return (
        <UserContext.Provider value={{ user, setUser, update, logout, initialized }}>
            {children}
        </UserContext.Provider>
    );
}

export function useUser() {
    return useContext(UserContext);
}