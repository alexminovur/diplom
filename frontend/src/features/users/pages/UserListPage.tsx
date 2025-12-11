// File: src/features/users/pages/UserListPage.tsx
import { useEffect, useState } from 'react';
import { getUsers, type User } from '../users';

export default function UserListPage() {
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    setError(null);
    setLoading(true);
    try {
      const data = await getUsers();
      setUsers(data ?? []);
    } catch (e: any) {
      setError(e?.message ?? 'Ошибка при загрузке пользователей');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  return (
    <div className="max-w-3xl">
      <header className="flex items-center justify-between mb-4">
        <h1 className="text-2xl font-bold">Пользователи</h1>
        <button
          onClick={load}
          className="px-3 py-1 bg-blue-600 text-white rounded hover:bg-blue-700"
          disabled={loading}
        >
          {loading ? 'Загрузка...' : 'Обновить'}
        </button>
      </header>

      {error && <div className="text-red-600 mb-4">{error}</div>}

      {!loading && users.length === 0 && !error && (
        <div className="text-gray-600">Пользователи не найдены</div>
      )}

      {users.length > 0 && (
        <ul className="space-y-2">
          {users.map((u) => (
            <li key={u.id} className="p-3 border rounded flex justify-between items-center">
              <div>
                <div className="font-medium">{u.name}</div>
                <div className="text-sm text-gray-500">{u.phone ?? '—'}</div>
              </div>
              <div className="text-sm text-gray-600">{u.role ?? 'user'}</div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}