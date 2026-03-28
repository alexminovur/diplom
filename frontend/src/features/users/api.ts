import client from '../auth/api/client';

export type UserRead = {
  id: number | string;
  name?: string;
  phone?: string;
  role?: string;
};

export async function getUser(userId: number | string) {
  const res = await client.get(`/api/users/get/${userId}`);
  return res.data as UserRead;
}

export async function updateUser(userId: number | string, payload: Partial<UserRead>) {
  const res = await client.put(`/api/users/${userId}`, payload);
  return res.data as UserRead;
}

export async function listUsers(role?: string) {
  const res = await client.get('/api/users', { params: role ? { role } : {} });
  return res.data as UserRead[];
}

export async function createUser(payload: Partial<UserRead>) {
  const res = await client.post('/api/users', payload);
  return res.data as UserRead;
}

export async function deleteUser(userId: number | string) {
  const res = await client.delete(`/api/users/${userId}`);
  return res.data;
}
