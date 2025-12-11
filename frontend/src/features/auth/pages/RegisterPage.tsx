import { useState } from "react";
import { useNavigate } from "react-router-dom";
import Button from "../components/Button";
import { startRegister, selectRegisterMethod, verifyRegister } from "../api/auth";
import { useUser } from "../../../shared/hooks/useUser";
import type { User } from "../../../shared/hooks/useUser";

type Props = { onClose: () => void };

export default function RegisterModal({ onClose }: Props) {
    const [step, setStep] = useState<"form" | "choose" | "otp">("form");
    const [name, setName] = useState("");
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
        if (!name || !phone) return setError("Введите имя и телефон");
        setLoading(true);
        try {
            const res = await startRegister({ name, phone });
            setSessionId(res.session_id);
            setMethods(res.methods ?? ["sms", "telegram"]);
            setStep("choose");
        } catch (e: any) {
            setError(e?.response?.data?.detail ?? "Ошибка регистрации");
        } finally {
            setLoading(false);
        }
    };

    const handleSelect = async (method: string) => {
        if (!sessionId) return;
        setLoading(true);
        setError(null);
        try {
            await selectRegisterMethod({ session_id: sessionId, method });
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
            // Ответ может содержать access_token и/или user/user_id
            const res = (await verifyRegister({ session_id: sessionId, code })) as {
                access_token?: string;
                user?: Partial<User> | { id?: string | number; name?: string; role?: string };
                user_id?: string | number;
            };

            if (res.access_token) localStorage.setItem("access_token", res.access_token);

            // Получаем id (в любом формате) и приводим к строке
            const idFromUser = res.user?.id;
            const id = idFromUser != null
                ? String(idFromUser)
                : (res.user_id != null ? String(res.user_id) : String(Date.now()));

            const simpleUser: User = { id };
            localStorage.setItem("app_user", JSON.stringify(simpleUser));
            setUser(simpleUser);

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

                {step === "form" && (
                    <>
                        <h2>Регистрация</h2>
                        <input className="modal-input mb-2" value={name} onChange={(e) => setName(e.target.value)} placeholder="Имя" />
                        <input className="modal-input" value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="+7..." />
                        <div className="modal-actions">
                            <Button onClick={handleStart}>{loading ? "Отправка..." : "Продолжить"}</Button>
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
                            <Button variant="ghost" onClick={() => setStep("form")}>Назад</Button>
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