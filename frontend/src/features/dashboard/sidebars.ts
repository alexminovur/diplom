export type SidebarItem = { label: string; to: string };

const CLIENT: SidebarItem[] = [
  { label: 'Мои заявки', to: '/dashboard/client/orders' },
  { label: 'История', to: '/dashboard/client/orders/history' },
  { label: 'Профиль', to: '/dashboard/client/profile' },
];

const MASTER: SidebarItem[] = [
  { label: 'Назначенные заявки', to: '/dashboard/master/orders' },
  { label: 'История', to: '/dashboard/master/orders/history' },
  { label: 'Профиль', to: '/dashboard/master/profile' },
];

const MANAGER: SidebarItem[] = [
  { label: 'Все заявки', to: '/dashboard/manager/orders' },
  { label: 'Мастера', to: '/dashboard/manager/masters' },
  { label: 'Клиенты', to: '/dashboard/manager/clients' },
  { label: 'История', to: '/dashboard/manager/orders/history' },
  { label: 'Профиль', to: '/dashboard/manager/profile' },
];

const ADMIN: SidebarItem[] = [
  { label: 'Дашборд', to: '/dashboard/admin/dashboard' },
  { label: 'Пользователи', to: '/dashboard/admin/users' },
  { label: 'Роли', to: '/dashboard/admin/roles' },
  { label: 'Все заявки', to: '/dashboard/admin/orders' },
  { label: 'Настройки', to: '/dashboard/admin/settings' },
  { label: 'Профиль', to: '/dashboard/admin/profile' },
];

export function getSidebarItems(role?: string) {
  const r = (role || '').toLowerCase();
  if (r === 'client' || r === 'клиент') return CLIENT;
  if (r === 'master' || r === 'technician' || r === 'мастер') return MASTER;
  if (r === 'manager' || r === 'диспетчер' || r === 'менеджер') return MANAGER;
  if (r === 'admin' || r === 'админ') return ADMIN;
  return CLIENT;
}
