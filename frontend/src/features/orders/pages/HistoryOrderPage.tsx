// File: `src/features/orders/pages/HistoryOrderPage.tsx`
import { useEffect, useState } from 'react';
import { fetchOrders } from '../api/api';
import styles from './HistoryOrderPage.module.css';

type Order = { id: string; title: string; createdAt: string };

export default function HistoryPage() {
  const [items, setItems] = useState<Order[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setLoading(true);
    fetchOrders()
      .then((d) => {
        const cutoff = Date.now() - 24 * 60 * 60 * 1000;
        setItems(d.filter(o => new Date(o.createdAt).getTime() < cutoff));
      })
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className={styles.root}>
      <h1 className="text-2xl font-bold mb-4">История</h1>
      {loading ? <div>Загрузка...</div> : (
        items.length === 0 ? <div>Нет завершённых заявок</div> : (
          <ul className={styles.list}>
            {items.map(o => (
              <li key={o.id} className={styles.card}>
                <div className="font-medium">{o.title}</div>
                <div className="text-sm text-gray-500">{o.createdAt}</div>
              </li>
            ))}
          </ul>
        )
      )}
    </div>
  );
}