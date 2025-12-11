import { useState } from "react";
import HeroSection from "../components/HeroSection";
import AuthButtons from "../components/AuthButtons";
import LoginModal from "../../auth/pages/LoginPage"
import RegisterModal from "../../auth/pages/RegisterPage"
import "../home.css";

export default function HomePage() {
    const [showLogin, setShowLogin] = useState(false);
    const [showRegister, setShowRegister] = useState(false);

    return (
        <div className="page-home">
            <HeroSection />
            <AuthButtons onLoginClick={() => setShowLogin(true)} onRegisterClick={() => setShowRegister(true)} />

            {showLogin && <LoginModal onClose={() => setShowLogin(false)} />}
            {showRegister && <RegisterModal onClose={() => setShowRegister(false)} />}
        </div>
    );
}