import { useEffect, useState } from 'react';
import { fetchOrders, updateOrder, deleteOrder } from '../../../../orders/api/api';
import { listUsers } from '../../../../users/api';

type Order = { id: string; title: string; description?: string; createdAt: string; status?: string; master_id?: string | number | null };
type User = { id: string | number; name?: string; role?: string };

export default function ManagerOrdersPage() {
  // const { user } = useUser();
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(false);
  const [masters, setMasters] = useState<User[]>([]);

  useEffect(() => {
    setLoading(true);
    fetchOrders().then((d) => setOrders(d)).finally(() => setLoading(false));
    // подгрузим список мастеров для назначения
    listUsers('master').then((u) => setMasters(u)).catch(() => setMasters([]));
  }, []);

  const handleAssign = async (orderId: string, masterId: string | number) => {
    try {
      const updated = await updateOrder(orderId, { master_id: masterId });
      setOrders((s) => s.map(o => o.id === updated.id ? updated as Order : o));
    } catch (err) {
      console.error('assign error', err);
    }
  };

  const handleDelete = async (id: string) => {
    await deleteOrder(id);
    setOrders((s) => s.filter(o => o.id !== id));
  };

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Все заявки</h1>
      {loading ? <div>Загрузка...</div> : (
        <ul>
          {orders.map(o => (
            <li key={o.id} className="p-3 border rounded mb-2">
              <div className="font-semibold">{o.title}</div>
              <div className="text-sm text-gray-600">{o.description}</div>
              <div className="text-xs text-gray-400">{o.createdAt}</div>
              <div className="mt-2 flex items-center gap-2">
                <select onChange={(e) => handleAssign(o.id, e.target.value)} defaultValue="">
                  <option value="">Назначить мастера</option>
                  {masters.map(m => <option key={m.id} value={String(m.id)}>{m.name}</option>)}
                </select>
                <button className="px-3 py-1 border rounded text-red-600" onClick={() => handleDelete(o.id)}>Удалить</button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
