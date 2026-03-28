import { NavLink, useNavigate } from 'react-router-dom';
import { useUser } from '../../../shared/hooks/useUser';
import styles from './Sidebar.module.css';
import { getSidebarItems } from '../sidebars';
import type { SidebarItem } from '../sidebars';

export default function Sidebar() {
  const { logout, user } = useUser();
  const nav = useNavigate();

  const doLogout = () => {
    logout();
    nav('/');
  };

  const linkClass = (isActive: boolean) => isActive ? `${styles.link} ${styles.active}` : styles.link;

  const items: SidebarItem[] = getSidebarItems(user?.role);

  return (
    <nav className={styles.nav}>
      <ul className={styles.list}>
        {items.map((it: SidebarItem) => (
          <li key={it.to}>
            <NavLink to={it.to} className={({ isActive }) => linkClass(isActive)}>
              {it.label}
            </NavLink>
          </li>
        ))}
      </ul>

      <div className={styles.footer}>
        <div className={styles.user}>Вы: {user?.name ?? 'гость'}</div>
        <button onClick={doLogout} className={styles.logout}>Выйти</button>
      </div>
    </nav>
  );
}