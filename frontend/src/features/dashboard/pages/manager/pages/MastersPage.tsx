import { useEffect, useState } from 'react';
import { listUsers } from '../../../../users/api';

export default function ManagerMastersPage() {
  const [masters, setMasters] = useState<any[]>([]);
  useEffect(() => { listUsers('master').then((m) => setMasters(m)).catch(() => setMasters([])); }, []);
  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Мастера</h1>
      <ul>
        {masters.map((m:any) => <li key={m.id} className="p-2 border rounded mb-2">{m.name} — {m.phone}</li>)}
      </ul>
    </div>
  );
}

