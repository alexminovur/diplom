import Button from "./Button";
import "../home.css";

export default function HeroSection() {
    return (
        <section className="hero">
            <div className="hero-inner">
                <h1 className="hero-title">Сервисный Центр «Молоток»</h1>
                <p className="hero-sub">
                    Ремонт любой бытовой техники. Быстро, надёжно и с гарантией.
                </p>
                <div className="hero-cta">
                    <Button variant="secondary" className="mr-4">Узнать больше</Button>
                    <Button variant="primary">Оформить заявку</Button>
                </div>
            </div>
        </section>
    );
}
