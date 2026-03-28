import { useEffect, useState } from 'react';
import { useUser } from '../../../../../shared/hooks/useUser';
import { fetchOrders } from '../../../../orders/api/api';

type Order = { id: string; title: string; description?: string; createdAt: string; status?: string; master_id?: string | number | null };

export default function MasterHistoryPage() {
  const { user } = useUser();
  const [items, setItems] = useState<Order[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!user) return;
    setLoading(true);
    fetchOrders().then((d) => {
      const doneValues = new Set(['done', 'completed', 'closed', 'finished']);
      const done = d.filter((o: any) => String(o.master_id) === String(user.id) && (o.status ? doneValues.has(String(o.status).toLowerCase()) : false));
      setItems(done);
    }).finally(() => setLoading(false));
  }, [user?.id]);

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">История выполненных</h1>
      {loading ? <div>Загрузка...</div> : (
        items.length === 0 ? <div>Нет выполненных заказов</div> : (
          <ul>
            {items.map(o => (
              <li key={o.id} className="p-3 border rounded mb-2">
                <div className="font-semibold">{o.title}</div>
                <div className="text-sm text-gray-600">{o.description}</div>
                <div className="text-xs text-gray-400">{o.createdAt} • {o.status}</div>
              </li>
            ))}
          </ul>
        )
      )}
    </div>
  );
}
