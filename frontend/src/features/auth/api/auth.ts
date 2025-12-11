import client from "./client";

type StartResponse = { session_id: string; methods?: string[] };
type VerifyResponse = { access_token: string; token_type?: string };

// --- Login ---
export const startLogin = async (data: { phone: string }): Promise<StartResponse> => {
    const res = await client.post("/api/auth/login/start", data);
    return res.data;
};

export const selectLoginMethod = async (data: { session_id: string; method: string }) => {
    const res = await client.post("/api/auth/login/select-method", data);
    return res.data;
};

export const verifyLogin = async (data: { session_id: string; code: string }): Promise<VerifyResponse> => {
    const res = await client.post("/api/auth/login/verify", data);
    return res.data;
};

// --- Register ---
export const startRegister = async (data: { name: string; phone: string }): Promise<StartResponse> => {
    const res = await client.post("/api/auth/register/start", data);
    return res.data;
};

export const selectRegisterMethod = async (data: { session_id: string; method: string }) => {
    const res = await client.post("/api/auth/register/select-method", data);
    return res.data;
};

export const verifyRegister = async (data: { session_id: string; code: string }): Promise<VerifyResponse> => {
    const res = await client.post("/api/auth/register/verify", data);
    return res.data;
};
