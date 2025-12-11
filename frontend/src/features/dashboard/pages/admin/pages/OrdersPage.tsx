import { useEffect, useState } from 'react';
import { fetchOrders, deleteOrder } from '../../../../orders/api/api';

export default function AdminOrdersPage(){
  const [orders, setOrders] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  useEffect(()=>{ setLoading(true); fetchOrders().then(o=>setOrders(o)).finally(()=>setLoading(false)); }, []);

  const handleDelete = async (id:any)=>{ await deleteOrder(id); setOrders(s=>s.filter(x=>x.id !== id)); };

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Все заявки</h1>
      {loading ? <div>Загрузка...</div> : (
        <ul>
          {orders.map(o => (
            <li key={o.id} className="p-3 border rounded mb-2 flex justify-between items-center">
              <div>
                <div className="font-semibold">{o.title}</div>
                <div className="text-sm text-gray-600">{o.description}</div>
                <div className="text-xs text-gray-400">{o.createdAt} • {o.status}</div>
              </div>
              <div>
                <button onClick={()=>handleDelete(o.id)} className="px-3 py-1 border rounded text-red-600">Удалить</button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

