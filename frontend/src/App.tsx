// -----------------------------
// 1. Импорт React
// -----------------------------
// import React from "react";

// -----------------------------
// 2. Импорт компонентов страниц
// -----------------------------
import HomePage from "./features/home/pages/HomePage";
import DashboardRoutes from "./features/dashboard/DashboardRoutes";
import { UserProvider } from './shared/hooks/useUser';
// -----------------------------
// 3. Импорт роутера
// -----------------------------
import { BrowserRouter as Router, Routes, Route, Navigate } from "react-router-dom";

// -----------------------------
// 4. Основной компонент приложения
// -----------------------------
export default function App() {
    return (
        <UserProvider>
            <Router>
                <Routes>
                    <Route path="/" element={<HomePage />} />
                    <Route path="/dashboard/*" element={<DashboardRoutes />} />
                    <Route path="*" element={<Navigate to="/" replace />} />
                </Routes>
            </Router>
        </UserProvider>
    );
}