// File: `src/features/orders/components/CreateOrderModal.tsx`
import React, { useState, useEffect } from 'react';
import Button from '../components/Button';
import { createOrder, updateOrder } from '../api/api'; // <-- правильный импорт на ../api (файл выше)
import type { Order } from '../api/api';
import { useUser } from '../../../shared/hooks/useUser';

type Props = {
    onClose: () => void;
    onCreated?: (order: Order) => void;
    // initialData: если передано — модал в режиме редактирования
    initialData?: Order | null;
    // onUpdated вызывается при успешном обновлении
    onUpdated?: (order: Order) => void;
};

export default function CreateOrderModal({ onClose, onCreated, initialData = null, onUpdated }: Props) {
    const { user } = useUser();
    const [title, setTitle] = useState('');
    const [description, setDescription] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        if (initialData) {
            setTitle(initialData.title || '');
            setDescription(initialData.description || '');
        }
    }, [initialData]);

    const handleSubmit = async (e?: React.FormEvent) => {
        e?.preventDefault();
        if (!title.trim()) return setError('Введите название');
        setLoading(true);
        setError(null);
        try {
            if (initialData) {
                // Режим редактирования
                const updated = await updateOrder(initialData.id, {
                    title: title.trim(),
                    description: description.trim() || undefined,
                });
                onUpdated && onUpdated(updated);
                onClose();
            } else {
                const o = await createOrder({
                    title: title.trim(),
                    description: description.trim() || undefined,
                    client_id: user?.id, // передаём текущего пользователя
                });
                onCreated && onCreated(o);
                onClose();
            }
        } catch (err: any) {
            setError(err?.response?.data?.detail ?? 'Ошибка создания');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40">
            <form onSubmit={handleSubmit} className="bg-white p-6 rounded shadow max-w-md w-full">
                <h2 className="text-xl font-semibold mb-4">{initialData ? 'Редактировать заказ' : 'Новый заказ'}</h2>
                <div className="mb-3">
                    <label className="block text-sm mb-1">Название</label>
                    <input className="w-full p-2 border rounded" value={title} onChange={(e) => setTitle(e.target.value)} />
                </div>
                <div className="mb-3">
                    <label className="block text-sm mb-1">Описание</label>
                    <textarea className="w-full p-2 border rounded" value={description} onChange={(e) => setDescription(e.target.value)} />
                </div>
                {error && <div className="text-red-600 mb-2">{error}</div>}
                <div className="flex justify-end gap-2">
                    <Button variant="secondary" onClick={onClose} type="button">Отмена</Button>
                    <Button type="submit">{loading ? (initialData ? 'Сохранение...' : 'Создание...') : (initialData ? 'Сохранить' : 'Создать')}</Button>
                </div>
            </form>
        </div>
    );
}