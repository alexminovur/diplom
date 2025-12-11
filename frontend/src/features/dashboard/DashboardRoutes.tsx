import { Routes, Route, Navigate } from 'react-router-dom';
import DashboardLayout from './DashboardLayout';
import { useUser } from '../../shared/hooks/useUser';

function RoleRedirect() {
  const { user, initialized } = useUser();
  if (!initialized) return null; // ждём, пока контекст инициализируется
  if (!user) return <Navigate to="/login" replace />;
  const role = (user.role || '').toLowerCase();
  if (role === 'client' || role === 'клиент') return <Navigate to="client/orders" replace />;
  if (role === 'master' || role === 'мастер' || role === 'technician') return <Navigate to="master/orders" replace />;
  if (role === 'manager' || role === 'менеджер' || role === 'диспетчер') return <Navigate to="manager/dashboard" replace />;
  if (role === 'admin' || role === 'админ') return <Navigate to="admin/dashboard" replace />;
  return <Navigate to="/login" replace />;
}

// client
import * as ClientOrdersPageMod from './pages/client/pages/OrdersPage';
import * as ClientHistoryPageMod from './pages/client/pages/HistoryOrderPage';
import * as ClientProfilePageMod from './pages/client/pages/ProfilePage';

// master
import * as MasterOrdersPageMod from './pages/master/pages/OrdersPage';
import * as MasterHistoryPageMod from './pages/master/pages/HistoryOrderPage';
import * as MasterProfilePageMod from './pages/master/pages/ProfilePage';

// manager
import * as ManagerDashboardPageMod from './pages/manager/pages/DashboardPage';
import * as ManagerOrdersPageMod from './pages/manager/pages/OrdersPage';
import * as ManagerCreatePageMod from './pages/manager/pages/CreateOrderPage';
import * as ManagerMastersPageMod from './pages/manager/pages/MastersPage';
import * as ManagerClientsPageMod from './pages/manager/pages/ClientsPage';
import * as ManagerHistoryPageMod from './pages/manager/pages/HistoryOrderPage';
import * as ManagerProfilePageMod from './pages/manager/pages/ProfilePage';

// admin
import * as AdminDashboardPageMod from './pages/admin/pages/DashboardPage';
import * as AdminUsersPageMod from './pages/admin/pages/UsersPage';
import * as AdminRolesPageMod from './pages/admin/pages/RolesPage';
import * as AdminOrdersPageMod from './pages/admin/pages/OrdersPage';
import * as AdminSettingsPageMod from './pages/admin/pages/SettingsPage';
import * as AdminProfilePageMod from './pages/admin/pages/ProfilePage';

const ClientOrdersPage: any = (ClientOrdersPageMod as any).default || (ClientOrdersPageMod as any);
const ClientHistoryPage: any = (ClientHistoryPageMod as any).default || (ClientHistoryPageMod as any);
const ClientProfilePage: any = (ClientProfilePageMod as any).default || (ClientProfilePageMod as any);

const MasterOrdersPage: any = (MasterOrdersPageMod as any).default || (MasterOrdersPageMod as any);
const MasterHistoryPage: any = (MasterHistoryPageMod as any).default || (MasterHistoryPageMod as any);
const MasterProfilePage: any = (MasterProfilePageMod as any).default || (MasterProfilePageMod as any);

const ManagerDashboardPage: any = (ManagerDashboardPageMod as any).default || (ManagerDashboardPageMod as any);
const ManagerOrdersPage: any = (ManagerOrdersPageMod as any).default || (ManagerOrdersPageMod as any);
const ManagerCreatePage: any = (ManagerCreatePageMod as any).default || (ManagerCreatePageMod as any);
const ManagerMastersPage: any = (ManagerMastersPageMod as any).default || (ManagerMastersPageMod as any);
const ManagerClientsPage: any = (ManagerClientsPageMod as any).default || (ManagerClientsPageMod as any);
const ManagerHistoryPage: any = (ManagerHistoryPageMod as any).default || (ManagerHistoryPageMod as any);
const ManagerProfilePage: any = (ManagerProfilePageMod as any).default || (ManagerProfilePageMod as any);

const AdminDashboardPage: any = (AdminDashboardPageMod as any).default || (AdminDashboardPageMod as any);
const AdminUsersPage: any = (AdminUsersPageMod as any).default || (AdminUsersPageMod as any);
const AdminRolesPage: any = (AdminRolesPageMod as any).default || (AdminRolesPageMod as any);
const AdminOrdersPage: any = (AdminOrdersPageMod as any).default || (AdminOrdersPageMod as any);
const AdminSettingsPage: any = (AdminSettingsPageMod as any).default || (AdminSettingsPageMod as any);
const AdminProfilePage: any = (AdminProfilePageMod as any).default || (AdminProfilePageMod as any);

export default function DashboardRoutes() {
  return (
    <Routes>
      <Route path="/" element={<DashboardLayout />}>
        <Route index element={<RoleRedirect />} />

        {/* client */}
        <Route path="client/orders" element={<ClientOrdersPage />} />
        <Route path="client/orders/history" element={<ClientHistoryPage />} />
        <Route path="client/profile" element={<ClientProfilePage />} />

        {/* master */}
        <Route path="master/orders" element={<MasterOrdersPage />} />
        <Route path="master/orders/history" element={<MasterHistoryPage />} />
        <Route path="master/profile" element={<MasterProfilePage />} />

        {/* manager */}
        <Route path="manager/dashboard" element={<ManagerDashboardPage />} />
        <Route path="manager/orders" element={<ManagerOrdersPage />} />
        <Route path="manager/orders/create" element={<ManagerCreatePage />} />
        <Route path="manager/masters" element={<ManagerMastersPage />} />
        <Route path="manager/clients" element={<ManagerClientsPage />} />
        <Route path="manager/orders/history" element={<ManagerHistoryPage />} />
        <Route path="manager/profile" element={<ManagerProfilePage />} />

        {/* admin */}
        <Route path="admin/dashboard" element={<AdminDashboardPage />} />
        <Route path="admin/users" element={<AdminUsersPage />} />
        <Route path="admin/roles" element={<AdminRolesPage />} />
        <Route path="admin/orders" element={<AdminOrdersPage />} />
        <Route path="admin/settings" element={<AdminSettingsPage />} />
        <Route path="admin/profile" element={<AdminProfilePage />} />

      </Route>
    </Routes>
  );
}