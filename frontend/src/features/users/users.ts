import client from "./client.ts";

export type User = {
    id: number;
    name: string;
    phone?: string;
    role?: string;
};

export const getUsers = async (): Promise<User[]> => {
    const response = await client.get("/users");
    return response.data;
};