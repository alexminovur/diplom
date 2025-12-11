import { useEffect, useState } from 'react';
import { fetchOrders } from '../../../../orders/api/api';
import { listUsers } from '../../../../users/api';

export default function AdminDashboardPage() {
  const [counts, setCounts] = useState({ orders: 0, clients: 0, masters: 0, users: 0 });

  useEffect(() => {
    async function load() {
      const orders = await fetchOrders();
      const users = await listUsers();
      const clients = await listUsers('client');
      const masters = await listUsers('master');
      setCounts({ orders: orders.length, users: users.length, clients: clients.length, masters: masters.length });
    }
    load().catch(console.error);
  }, []);

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Admin — Панель</h1>
      <div className="grid grid-cols-4 gap-4">
        <div className="p-4 border rounded">Заказы: <strong>{counts.orders}</strong></div>
        <div className="p-4 border rounded">Пользователи: <strong>{counts.users}</strong></div>
        <div className="p-4 border rounded">Клиенты: <strong>{counts.clients}</strong></div>
        <div className="p-4 border rounded">Мастера: <strong>{counts.masters}</strong></div>
      </div>
    </div>
  );
}

