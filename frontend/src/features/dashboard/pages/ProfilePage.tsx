// File: `src/features/dashboard/pages/ProfilePage.tsx`
import React, { useState, useEffect } from 'react';
import { useUser } from '../../../shared/hooks/useUser';
import styles from './ProfilePage.module.css';

export default function ProfilePage() {
  const { user, update } = useUser();
  const [name, setName] = useState(user?.name ?? '');
  const [phone, setPhone] = useState(user?.phone ?? '');
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    setName(user?.name ?? '');
    setPhone(user?.phone ?? '');
  }, [user]);

  const save = async (e?: React.FormEvent) => {
    e?.preventDefault();
    setSaving(true);
    try {
      update({ name, phone });
    } finally {
      setSaving(false);
    }
  };

  if (!user) return <div>Не авторизован</div>;

  return (
    <div className={styles.root}>
      <h1 className="text-2xl font-bold mb-4">Профиль</h1>
      <form onSubmit={save} className={styles.form}>
        <div>
          <label className="block text-sm">Имя</label>
          <input value={name} onChange={(e) => setName(e.target.value)} className="w-full p-2 border rounded" />
        </div>
        <div>
          <label className="block text-sm">Телефон</label>
          <input value={phone} onChange={(e) => setPhone(e.target.value)} className="w-full p-2 border rounded" />
        </div>
        <div>
          <button disabled={saving} className="px-4 py-2 bg-blue-600 text-white rounded">
            {saving ? 'Сохранение...' : 'Сохранить'}
          </button>
        </div>
      </form>
    </div>
  );
}