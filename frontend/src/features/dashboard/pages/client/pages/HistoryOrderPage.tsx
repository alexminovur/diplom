import { useEffect, useState } from 'react';
import { useUser } from '../../../../../shared/hooks/useUser';
import { fetchOrders } from '../../../../orders/api/api';

type Order = { id: string; title: string; description?: string; createdAt: string; status?: string; client_id?: string | number };

export default function ClientHistoryPage() {
  const { user } = useUser();
  const [items, setItems] = useState<Order[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!user) return;
    setLoading(true);
    fetchOrders(user.id)
      .then((d) => {
        // если есть поле status — считаем завершёнными те, у которых status в этих значениях
        const doneValues = new Set(['done', 'completed', 'closed', 'finished']);
        const done = d.filter((o: any) => {
          if (o.status) return doneValues.has(String(o.status).toLowerCase());
          // fallback: older than 7 дней
          const sevenDaysAgo = Date.now() - 7 * 24 * 60 * 60 * 1000;
          return new Date(o.createdAt).getTime() < sevenDaysAgo;
        });
        setItems(done);
      })
      .finally(() => setLoading(false));
  }, [user?.id]);

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">История</h1>
      {loading ? (
        <div>Загрузка...</div>
      ) : items.length === 0 ? (
        <div>Нет завершённых заявок</div>
      ) : (
        <ul>
          {items.map((o) => (
            <li key={o.id} className="p-3 border rounded mb-2">
              <div className="font-semibold">{o.title}</div>
              {o.description && <div className="text-sm text-gray-600">{o.description}</div>}
              <div className="text-xs text-gray-400">{o.createdAt} {o.status ? ` • ${o.status}` : ''}</div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
