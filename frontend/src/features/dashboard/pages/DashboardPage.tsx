// File: `src/features/dashboard/DashboardPage.tsx`
import DashboardLayout from '../DashboardLayout';
import { useUser } from '@/shared/hooks/useUser';
import styles from './DashboardPage.module.css';

export default function DashboardPage() {
    const { user } = useUser();

    return (
        <DashboardLayout>
            <div className={styles.root}>
                <h1>Панель — {user?.name ?? 'гость'}</h1>

                {user?.role === 'admin' && (
                    <section className={styles.section}>
                        <h2>Admin: управление пользователями</h2>
                    </section>
                )}

                {user?.role === 'manager' && (
                    <section className={styles.section}>
                        <h2>Manager: заказы и отчёты</h2>
                    </section>
                )}

                {(!user || user.role === 'user') && (
                    <section className={styles.section}>
                        <h2>Пользователь: создание заказов</h2>
                    </section>
                )}
            </div>
        </DashboardLayout>
    );
}