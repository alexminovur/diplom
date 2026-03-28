import { Suspense, lazy } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import DashboardLayout from '@/shared/layouts/DashboardLayout';
import HomePage from '@/features/home/pages/HomePage';
import LoginPage from '@/features/auth/pages/LoginPage';

const OrdersPage = lazy(() => import('../features/orders/pages/OrdersPage'));
const UsersPage = lazy(() => import('../features/users/pages/UserListPage'));

export default function AppRoutes() {
    return (
        <Suspense fallback={<div>Загрузка...</div>}>
            <Routes>
                <Route path="/" element={<HomePage />} />
                <Route path="/login" element={<LoginPage onClose={() => {}} />} />

                <Route path="/dashboard" element={<DashboardLayout />}>
                    <Route index element={<Navigate to="orders" replace />} />
                    <Route path="orders" element={<OrdersPage />} />
                    <Route path="users" element={<UsersPage />} />
                    {/* другие фичи: reports, settings и т.д. */}
                </Route>

                <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
        </Suspense>
    );
}