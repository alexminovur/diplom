import { useEffect, useState } from 'react';
import { fetchOrders, deleteOrder } from '../../../../orders/api/api';
import CreateOrderModal from '../../../../orders/components/CreateOrderModal';
import { useUser } from '../../../../../shared/hooks/useUser';

type Order = { id: string; title: string; description?: string; createdAt: string; client_id?: string | number };

export default function ClientOrdersPage() {
  const { user } = useUser();
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(false);
  const [showModal, setShowModal] = useState(false);
  const [editing, setEditing] = useState<Order | null>(null);

  useEffect(() => {
    if (!user) return;
    setLoading(true);
    fetchOrders(user.id)
      .then((d) => setOrders(d))
      .finally(() => setLoading(false));
  }, [user?.id]);

  const handleCreated = (o: Order) => setOrders((s) => [o, ...s]);
  const handleDelete = async (id: string) => {
    await deleteOrder(id);
    setOrders((s) => s.filter((o) => o.id !== id));
  };

  return (
    <div>
      <header className="flex items-center justify-between mb-4">
        <h1 className="text-2xl font-bold">Мои заявки</h1>
        <div>
          <button className="px-3 py-1 bg-blue-600 text-white rounded" onClick={() => setShowModal(true)}>
            Создать заявку
          </button>
        </div>
      </header>

      {loading ? (
        <div>Загрузка...</div>
      ) : orders.length === 0 ? (
        <div>Нет текущих заявок</div>
      ) : (
        <ul>
          {orders.map((o) => (
            <li key={o.id} className="p-3 border rounded mb-2 flex justify-between items-start">
              <div>
                <div className="font-semibold">{o.title}</div>
                {o.description && <div className="text-sm text-gray-600">{o.description}</div>}
                <div className="text-xs text-gray-400">{o.createdAt}</div>
              </div>
              <div className="flex gap-2">
                <button
                  className="px-2 py-1 border rounded"
                  onClick={() => {
                    setEditing(o);
                    setShowModal(true);
                  }}
                >
                  Редактировать
                </button>
                <button className="px-2 py-1 border rounded text-red-600" onClick={() => handleDelete(o.id)}>
                  Удалить
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}

      {showModal && (
        <CreateOrderModal
          onClose={() => setShowModal(false)}
          onCreated={(o) => {
            handleCreated(o as Order);
            setShowModal(false);
          }}
        />
      )}

      {editing && (
        <CreateOrderModal
          onClose={() => setEditing(null)}
          initialData={editing}
          onUpdated={(updated) => {
            setOrders((s) => s.map((it) => (String(it.id) === String(updated.id) ? updated : it)));
            setEditing(null);
          }}
        />
      )}
    </div>
  );
}
