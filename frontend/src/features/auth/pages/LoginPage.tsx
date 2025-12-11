// File: `src/pages/LoginPage.tsx`
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import Button from "../components/Button";
import { startLogin, selectLoginMethod, verifyLogin } from "../api/auth";
import { useUser } from "../../../shared/hooks/useUser";
import type { User } from "../../../shared/hooks/useUser";

type Props = { onClose: () => void };

export default function LoginModal({ onClose }: Props) {
    const [step, setStep] = useState<"phone" | "choose" | "otp">("phone");
    const [phone, setPhone] = useState("");
    const [sessionId, setSessionId] = useState<string | null>(null);
    const [methods, setMethods] = useState<string[]>([]);
    const [selectedMethod, setSelectedMethod] = useState<string | null>(null);
    const [code, setCode] = useState("");
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const navigate = useNavigate();
    const { setUser } = useUser();

    const handleStart = async () => {
        setError(null);
        if (!phone) return setError("Введите телефон");
        setLoading(true);
        try {
            const res = await startLogin({ phone });
            setSessionId(res.session_id);
            setMethods(res.methods ?? ["sms", "telegram"]);
            setStep("choose");
        } catch (e: any) {
            setError(e?.response?.data?.detail ?? "Ошибка начала входа");
        } finally {
            setLoading(false);
        }
    };

    const handleSelect = async (method: string) => {
        if (!sessionId) return;
        setLoading(true);
        setError(null);
        try {
            await selectLoginMethod({ session_id: sessionId, method });
            setSelectedMethod(method);
            setStep("otp");
        } catch (e: any) {
            setError(e?.response?.data?.detail ?? "Ошибка выбора метода");
        } finally {
            setLoading(false);
        }
    };

    const handleVerify = async () => {
        if (!sessionId) return;
        if (!code) return setError("Введите код");
        setLoading(true);
        setError(null);
        try {
            const res = (await verifyLogin({ session_id: sessionId, code })) as {
                access_token?: string;
                user?: Partial<User> | { id?: string | number; name?: string; role?: string };
                user_id?: string | number;
                name?: string;
                role?: string;
            };

            if (res.access_token) {
                localStorage.setItem("access_token", res.access_token);
            }

            // Получаем id/name/role: сначала из res.user, затем из верхнего уровня
            const rawId = res.user?.id ?? res.user_id;
            const id = rawId != null ? String(rawId) : undefined;
            const name = (res.user as any)?.name ?? res.name ?? undefined;
            const role = (res.user as any)?.role ?? res.role ?? undefined;

            if (id) {
                const simpleUser: User = {
                    id,
                    ...(name ? { name } : {}),
                    ...(role ? { role } : {}),
                };
                localStorage.setItem("app_user", JSON.stringify(simpleUser));
                setUser(simpleUser);
            } else {
                localStorage.removeItem("app_user");
                setUser(null);
            }

            onClose();
            navigate("/dashboard", { replace: true });
        } catch (e: any) {
            setError(e?.response?.data?.detail ?? "Неверный код");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="modal-backdrop">
            <div className="modal">
                <button className="absolute top-2 right-2" onClick={onClose}>✕</button>

                {step === "phone" && (
                    <>
                        <h2>Вход — введите телефон</h2>
                        <input className="modal-input" value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="+7..." />
                        <div className="modal-actions">
                            <Button onClick={handleStart} type="button">{loading ? "Отправка..." : "Подтвердить"}</Button>
                            <Button variant="secondary" onClick={onClose}>Отмена</Button>
                        </div>
                        {error && <div className="text-red-600 mt-2">{error}</div>}
                    </>
                )}

                {step === "choose" && (
                    <>
                        <h2>Выберите метод подтверждения</h2>
                        <div className="flex gap-2">
                            {methods.map((m) => (
                                <Button key={m} onClick={() => handleSelect(m)} variant="secondary">
                                    {m === "sms" ? "По SMS" : m === "telegram" ? "Через Telegram" : m}
                                </Button>
                            ))}
                        </div>
                        <div className="modal-actions mt-4">
                            <Button variant="ghost" onClick={() => setStep("phone")}>Назад</Button>
                        </div>
                        {error && <div className="text-red-600 mt-2">{error}</div>}
                    </>
                )}

                {step === "otp" && (
                    <>
                        <h2>Введите код</h2>
                        <p className="text-sm text-gray-600 mb-2">Код отправлен методом: {selectedMethod}</p>
                        <input className="modal-input" value={code} onChange={(e) => setCode(e.target.value)} placeholder="Код" />
                        <div className="modal-actions">
                            <Button onClick={handleVerify}>{loading ? "Проверка..." : "Подтвердить код"}</Button>
                            <Button variant="secondary" onClick={() => { setStep("choose"); setCode(""); }}>Назад</Button>
                        </div>
                        {error && <div className="text-red-600 mt-2">{error}</div>}
                    </>
                )}
            </div>
        </div>
    );
}