import { useEffect, useState } from 'react';
import { fetchOrders, updateOrder, deleteOrder } from '../../../../orders/api/api';
import { useUser } from '../../../../../shared/hooks/useUser';

type Order = { id: string; title: string; description?: string; createdAt: string; status?: string; master_id?: string | number | null };

export default function MasterOrdersPage() {
  const { user } = useUser();
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!user) return;
    setLoading(true);
    fetchOrders().then((d) => {
      const assigned = d.filter((o: any) => String(o.master_id) === String(user.id));
      setOrders(assigned);
    }).finally(() => setLoading(false));
  }, [user?.id]);

  const takeOrder = async (orderId: string) => {
    if (!user) return;
    try {
      const updated = await updateOrder(orderId, { master_id: user.id, status: 'in_progress' });
      setOrders((s) => s.map(o => o.id === updated.id ? updated : o));
    } catch (err) { console.error(err); }
  };

  const finishOrder = async (orderId: string) => {
    try {
      const updated = await updateOrder(orderId, { status: 'done' });
      setOrders((s) => s.map(o => o.id === updated.id ? updated : o));
    } catch (err) { console.error(err); }
  };

  const handleDelete = async (id: string) => {
    await deleteOrder(id);
    setOrders((s) => s.filter(o => o.id !== id));
  };

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Назначенные заявки</h1>
      {loading ? <div>Загрузка...</div> : (
        orders.length === 0 ? <div>Нет назначенных заявок</div> : (
          <ul>
            {orders.map(o => (
              <li key={o.id} className="p-3 border rounded mb-2">
                <div className="font-semibold">{o.title}</div>
                <div className="text-sm text-gray-600">{o.description}</div>
                <div className="text-xs text-gray-400">{o.createdAt} {o.status ? ` • ${o.status}` : ''}</div>
                <div className="mt-2 flex gap-2">
                  {user && String(o.master_id) !== String(user.id) && (
                    <button onClick={() => takeOrder(o.id)} className="px-3 py-1 border rounded">Взять в работу</button>
                  )}
                  {o.status !== 'done' && <button onClick={() => finishOrder(o.id)} className="px-3 py-1 bg-green-600 text-white rounded">Завершить</button>}
                  <button onClick={() => handleDelete(o.id)} className="px-3 py-1 border rounded text-red-600">Удалить</button>
                </div>
              </li>
            ))}
          </ul>
        )
      )}
    </div>
  );
}
