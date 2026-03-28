import { useState, useEffect } from 'react';
import { useUser } from '../../../../../shared/hooks/useUser';
import { updateUser } from '../../../../users/api';

export default function ClientProfilePage() {
    const { user, setUser } = useUser();
    const [editing, setEditing] = useState(false);
    const [name, setName] = useState(user?.name ?? '');
    const [phone, setPhone] = useState(user?.phone ?? '');
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        // sync local state when user changes
        setName(user?.name ?? '');
        setPhone(user?.phone ?? '');
    }, [user?.id]);

    const handleSave = async () => {
        if (!user) return;
        setLoading(true);
        try {
            const updated = await updateUser(user.id, { name, phone });
            // обновить контекст
            setUser({ ...user, name: updated.name, phone: updated.phone });
            setEditing(false);
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    if (!user) return <div>Не авторизован</div>;

    return (
        <div>
            <h1 className="text-2xl font-bold mb-4">Профиль</h1>

            {editing ? (
                <div className="max-w-md">
                    <label className="block mb-2">Имя</label>
                    <input value={name} onChange={(e) => setName(e.target.value)} className="w-full p-2 border rounded mb-3" />
                    <label className="block mb-2">Телефон</label>
                    <input value={phone} onChange={(e) => setPhone(e.target.value)} className="w-full p-2 border rounded mb-3" />
                    <div className="flex gap-2">
                        <button className="px-3 py-1 border rounded" onClick={() => setEditing(false)} disabled={loading}>Отмена</button>
                        <button className="px-3 py-1 bg-blue-600 text-white rounded" onClick={handleSave} disabled={loading}>{loading ? 'Сохранение...' : 'Сохранить'}</button>
                    </div>
                </div>
            ) : (
                <div>
                    <div className="mb-2">Имя: <strong>{user.name}</strong></div>
                    <div className="mb-4">Телефон: <strong>{user.phone ?? '-'}</strong></div>
                    <button className="px-3 py-1 bg-blue-600 text-white rounded" onClick={() => setEditing(true)}>Редактировать</button>
                </div>
            )}
        </div>
    );
}
