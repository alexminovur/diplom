// File: `src/features/orders/pages/OrdersPage.tsx`
import { useEffect, useState } from 'react';
import Button from '../components/Button';
import { fetchOrders, deleteOrder } from '../api/api';
import type { Order } from '../api/api';
import CreateOrderModal from '../components/CreateOrderModal';
import { useUser } from '../../../shared/hooks/useUser';
import styles from './OrdersPage.module.css';

export default function OrdersPage() {
    const { user } = useUser();
    const [orders, setOrders] = useState<Order[]>([]);
    const [loading, setLoading] = useState(false);
    const [showModal, setShowModal] = useState(false);

    useEffect(() => {
        if (user === undefined) return;
        setLoading(true);
        fetchOrders(user?.id).then(setOrders).finally(() => setLoading(false));
    }, [user?.id]);

    const handleAddClick = () => setShowModal(true);
    const handleCreated = (o: Order) => setOrders((s) => [o, ...s]);
    const handleDelete = async (id: string) => {
        await deleteOrder(id);
        setOrders((s) => s.filter(o => o.id !== id));
    };

    return (
        <div className={styles.page}>
            <div className={styles.root}>
                <header className={styles.header}>
                    <h1 className="text-2xl font-bold">Заказы</h1>
                    <Button onClick={handleAddClick}>Добавить заказ</Button>
                </header>

                {loading ? <div>Загрузка...</div> : (
                    <ul className={styles.list}>
                        {orders.map(o => (
                            <li key={o.id} className={styles.item}>
                                <div className={styles.itemLeft}>
                                    <div className={styles.itemTitle}>{o.title}</div>
                                    {o.description && <div className={styles.itemDesc}>{o.description}</div>}
                                    <div className={styles.itemMeta}>{o.createdAt}</div>
                                </div>
                                <div className={styles.actions}>
                                    <Button
                                        variant="secondary"
                                        className={`${styles.actionButton} ${styles.edit}`}
                                        onClick={() => {/* редактирование */}}
                                    >
                                        Редактировать
                                    </Button>
                                    <Button
                                        variant="ghost"
                                        className={`${styles.actionButton} ${styles.delete}`}
                                        onClick={() => handleDelete(o.id)}
                                    >
                                        Удалить
                                    </Button>
                                </div>
                            </li>
                        ))}
                    </ul>
                )}

                {showModal && (
                    <CreateOrderModal
                        onClose={() => setShowModal(false)}
                        onCreated={handleCreated}
                    />
                )}
            </div>
        </div>
    );
}