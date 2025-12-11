import React from "react";

interface ButtonProps {
    children: React.ReactNode;
    onClick?: () => void;
    variant?: "primary" | "secondary" | "ghost";
    className?: string;
    type?: "button" | "submit" | "reset";
}

const base = "px-4 py-2 rounded font-semibold transition active:scale-95";
const variants: Record<string, string> = {
    primary: "bg-blue-600 text-white hover:bg-blue-700",
    secondary: "bg-white text-blue-600 border hover:bg-gray-100",
    ghost: "bg-transparent text-white hover:underline",
};

export default function Button({
                                   children,
                                   onClick,
                                   variant = "primary",
                                   className = "",
                                   type = "button",
                               }: ButtonProps) {
    return (
        <button type={type} onClick={onClick} className={`${base} ${variants[variant]} ${className}`}>
            {children}
        </button>
    );
}