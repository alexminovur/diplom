// typescript
// File: `src/features/orders/api.ts`
import client from '../../auth/api/client';

export type Order = {
    id: string;
    title: string;
    createdAt: string;
    description?: string;
    client_id?: string | number;
    status?: string;
    master_id?: string | number | null;
    manager_id?: string | number | null;
};

export const fetchOrders = async (clientId?: string | number): Promise<Order[]> => {
    const res = await client.get('/api/orders', {
        params: clientId ? { client_id: clientId } : {},
    });
    const data = res.data as Order[];
    if (clientId == null) return data;
    return data.filter((o) => String(o.client_id) === String(clientId));
};

// POST на /orders/create — совпадает с сервером/моком
export const createOrder = async (data: { title: string; description?: string; client_id?: string | number }): Promise<Order> => {
    const res = await client.post('/api/orders/create', data);
    return res.data as Order;
};

// PUT /orders/update/{order_id}
export const updateOrder = async (orderId: string | number, payload: Partial<Order>): Promise<Order> => {
    const res = await client.put(`/api/orders/update/${orderId}`, payload);
    return res.data as Order;
};

// Исправлен путь удаления на /orders/delete/:id чтобы совпадать с сервером/моком
export const deleteOrder = async (id: string): Promise<void> => {
    await client.delete(`/api/orders/delete/${id}`);
};