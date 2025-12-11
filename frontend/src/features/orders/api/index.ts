import client from '../../auth/api/client';

export type Order = {
    id: string;
    title: string;
    createdAt: string;
    description?: string;
};

let mockOrders: Order[] = [
    { id: '1', title: 'Тестовый заказ 1', createdAt: new Date().toISOString(), description: 'Описание 1' },
    { id: '2', title: 'Тестовый заказ 2', createdAt: new Date().toISOString(), description: 'Описание 2' },
];

// Небольшая утилита для имитации задержки
const delay = (ms = 300) => new Promise((res) => setTimeout(res, ms));

export const fetchOrders = async (): Promise<Order[]> => {
    try {
        const res = await client.get('/api/orders');
        return res.data as Order[];
    } catch (err) {
        await delay();
        return mockOrders;
    }
};

export const createOrder = async (data: { title: string; description?: string }): Promise<Order> => {
    try {
        const res = await client.post('/api/orders/create', data);
        return res.data as Order;
    } catch (err) {
        await delay();
        const o: Order = {
            id: String(Date.now()),
            title: data.title,
            description: data.description,
            createdAt: new Date().toISOString(),
        };
        mockOrders = [o, ...mockOrders];
        return o;
    }
};

export const deleteOrder = async (id: string): Promise<void> => {
    try {
        await client.delete(`/api/orders/delete/${id}`);
        return;
    } catch (err) {
        await delay();
        mockOrders = mockOrders.filter((m) => m.id !== id);
        return;
    }
};