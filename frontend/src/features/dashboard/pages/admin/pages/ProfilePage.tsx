import { useUser } from '../../../../../shared/hooks/useUser';

export default function AdminProfilePage() {
  const { user } = useUser();
  return (
    <div>
      <h1>Профиль администратора (admin/profile)</h1>
      <div>Имя: {user?.name}</div>
      <div>Роль: {user?.role}</div>
    </div>
  );
}
