import { useEffect, useState } from 'react';
import { listUsers, createUser, deleteUser, updateUser } from '../../../../users/api';

export default function AdminUsersPage() {
  const [users, setUsers] = useState<any[]>([]);
  const [name, setName] = useState('');
  const [phone, setPhone] = useState('');
  const [role, setRole] = useState('client');

  useEffect(() => { listUsers().then(u => setUsers(u)).catch(()=>setUsers([])); }, []);

  const handleCreate = async () => {
    const u = await createUser({ name, phone, role });
    setUsers(s => [u, ...s]);
    setName(''); setPhone('');
  };

  const handleDelete = async (id: any) => {
    await deleteUser(id);
    setUsers(s => s.filter(x => x.id !== id));
  };

  const handleRole = async (id: any, newRole: string) => {
    const updated = await updateUser(id, { role: newRole });
    setUsers(s => s.map(x => x.id === updated.id ? updated : x));
  };

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4">Пользователи</h1>
      <div className="mb-4 max-w-md">
        <input value={name} onChange={(e)=>setName(e.target.value)} placeholder="Имя" className="border p-2 w-full mb-2" />
        <input value={phone} onChange={(e)=>setPhone(e.target.value)} placeholder="Телефон" className="border p-2 w-full mb-2" />
        <select value={role} onChange={(e)=>setRole(e.target.value)} className="border p-2 w-full mb-2">
          <option value="client">client</option>
          <option value="master">master</option>
          <option value="manager">manager</option>
          <option value="admin">admin</option>
        </select>
        <button onClick={handleCreate} className="px-3 py-1 bg-blue-600 text-white rounded">Создать</button>
      </div>

      <ul>
        {users.map(u => (
          <li key={u.id} className="p-3 border rounded mb-2 flex justify-between items-center">
            <div>
              <div className="font-semibold">{u.name}</div>
              <div className="text-sm text-gray-600">{u.phone} • {u.role}</div>
            </div>
            <div className="flex gap-2">
              <select defaultValue={u.role} onChange={(e)=>handleRole(u.id, e.target.value)}>
                <option value="client">client</option>
                <option value="master">master</option>
                <option value="manager">manager</option>
                <option value="admin">admin</option>
              </select>
              <button onClick={()=>handleDelete(u.id)} className="px-3 py-1 border rounded text-red-600">Удалить</button>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}

