import { useEffect, useState } from 'react';
import { listUsers, updateUser } from '../../../../users/api';

const ROLES = ['client','master','manager','admin'];

export default function AdminRolesPage(){
  const [users, setUsers] = useState<any[]>([]);
  useEffect(()=>{ listUsers().then(u=>setUsers(u)).catch(()=>setUsers([])); }, []);

  const setRole = async (id:any, role:string)=>{
    const updated = await updateUser(id, { role });
    setUsers(s => s.map(x => x.id === updated.id ? updated : x));
  };

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Роли</h1>
      <ul>
        {users.map(u => (
          <li key={u.id} className="p-3 border rounded mb-2 flex justify-between items-center">
            <div>{u.name} • {u.role}</div>
            <div>
              <select defaultValue={u.role} onChange={(e)=>setRole(u.id, e.target.value)}>
                {ROLES.map(r => <option key={r} value={r}>{r}</option>)}
              </select>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}

