import { useEffect, useState } from 'react';
import { listUsers } from '../../../../users/api';

export default function ManagerClientsPage() {
  const [clients, setClients] = useState<any[]>([]);
  useEffect(() => { listUsers('client').then((c) => setClients(c)).catch(() => setClients([])); }, []);
  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Клиенты</h1>
      <ul>
        {clients.map((c:any) => <li key={c.id} className="p-2 border rounded mb-2">{c.name} — {c.phone}</li>)}
      </ul>
    </div>
  );
}

