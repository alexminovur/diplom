import { useEffect, useState } from 'react';
import { fetchOrders } from '../../../../orders/api/api';

export default function ManagerHistoryPage() {
  const [items, setItems] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setLoading(true);
    fetchOrders().then((d) => {
      const doneValues = new Set(['done', 'completed', 'closed', 'finished']);
      const done = d.filter((o: any) => o.status ? doneValues.has(String(o.status).toLowerCase()) : false);
      setItems(done);
    }).finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">История заявок</h1>
      {loading ? <div>Загрузка...</div> : (
        items.length === 0 ? <div>Нет завершённых заявок</div> : (
          <ul>
            {items.map(o => <li key={o.id} className="p-3 border rounded mb-2">{o.title} — {o.status}</li>)}
          </ul>
        )
      )}
    </div>
  );
}

