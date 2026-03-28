import Button from "./Button";

type Props = {
    onLoginClick: () => void;
    onRegisterClick: () => void;
};

export default function AuthButtons({ onLoginClick, onRegisterClick }: Props) {
    return (
        <div className="auth-buttons">
            <Button variant="secondary" onClick={onLoginClick}>Войти</Button>
            <Button variant="primary" onClick={onRegisterClick}>Регистрация</Button>
        </div>
    );
}