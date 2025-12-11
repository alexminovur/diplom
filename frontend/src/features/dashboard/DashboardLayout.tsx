import type { ReactNode } from 'react';
import { Outlet } from 'react-router-dom';
import Sidebar from './components/Sidebar';
import styles from './DashboardLayout.module.css';

type Props = {
    children?: ReactNode;
};

export default function DashboardLayout({ children }: Props) {
    return (
        <div className={styles.layout}>
            <aside className={styles.sidebar}>
                <Sidebar />
            </aside>
            <main className={styles.main}>
                {children ?? <Outlet />}
            </main>
        </div>
    );
}