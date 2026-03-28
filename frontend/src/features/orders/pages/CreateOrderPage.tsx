// File: `src/features/orders/pages/CreateOrderPage.tsx`
import React, { useState } from 'react';
import { createOrder } from '../api/api';
import { useNavigate } from 'react-router-dom';
import { useUser } from '../../../shared/hooks/useUser';
import styles from './CreateOrderPage.module.css';

export default function CreateOrderPage() {
  const [title, setTitle] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const { user } = useUser();

  const handleSubmit = async (e?: React.FormEvent) => {
    e?.preventDefault();
    if (!title.trim()) return;
    setLoading(true);
    try {
      await createOrder({ title: title.trim(), client_id: user?.id });
      navigate('/dashboard/orders');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={styles.root}>
      <h1 className="text-2xl font-bold mb-4">Создать заявку</h1>
      <form onSubmit={handleSubmit} className={styles.form}>
        <input
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Название заявки"
          className="w-full p-2 border rounded"
        />
        <div>
          <button className="px-4 py-2 bg-blue-600 text-white rounded" disabled={loading}>
            {loading ? 'Создание...' : 'Создать'}
          </button>
        </div>
      </form>
    </div>
  );
}