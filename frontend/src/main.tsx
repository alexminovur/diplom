// -----------------------------
// 1. Импорт React и ReactDOM
// -----------------------------
import React from "react";
import ReactDOM from "react-dom/client";

// -----------------------------
// 2. Импорт глобальных стилей
// -----------------------------
import "./global.css";

// -----------------------------
// 3. Импорт корневого компонента приложения
// -----------------------------
import App from "./App";

// -----------------------------
// 4. Создание корня (root)
// -----------------------------
const root = ReactDOM.createRoot(
  document.getElementById("root") as HTMLElement
);

// -----------------------------
// 5. Рендер приложения
// -----------------------------
root.render(
 <React.StrictMode>
    <App />
 </React.StrictMode>
);