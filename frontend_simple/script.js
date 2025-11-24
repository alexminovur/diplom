const API_URL = "http://127.0.0.1:8000/users/";

function logDebug(message, data = null) {
    const panel = document.getElementById("debug-panel");
    const time = new Date().toLocaleTimeString();

    let text = `[${time}] ${message}`;
    if (data) text += " → " + JSON.stringify(data);

    const div = document.createElement("div");
    div.textContent = text;

    panel.appendChild(div);
    panel.scrollTop = panel.scrollHeight; // Автопрокрутка
}

async function loadUsers() {
    const res = await fetch(API_URL);
    const users = await res.json();
    const list = document.getElementById("users");

    // показываем только активных пользователей
    list.innerHTML = users
        .filter(u => u.is_active)
        .map(u => `<p>${u.id}. ${u.name} — ${u.email} (${u.phone || "-"})</p>`)
        .join("");
}

async function addUser() {
    const name = document.getElementById("name").value.trim();
    const email = document.getElementById("email").value.trim();
    const phone = document.getElementById("phone").value.trim();
    const password = document.getElementById("password").value;

//    logDebug("Кнопка добавить нажата");

//    if (!name || !email || !password) {
//        alert("Имя, email и пароль обязательны!");
//        return;
//    }

    const body = {
        name,
        email,
        phone: phone || null,
        role: "client",
        password_hash: password
    };

//    logDebug("Отправляю запрос на создание пользователя", body);

    const res = await fetch(API_URL, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(body)
    });

    if (!res.ok) {
        const err = await res.json();
        alert("Ошибка при добавлении: " + (err.detail || JSON.stringify(err)));
        return;
    }

    await loadUsers();
}

async function delUser() {
    const idInput = document.getElementById("id");
    const id = idInput.value.trim();
    if (!id) {
        alert("Введите ID пользователя");
        return;
    }

    const res = await fetch(`${API_URL}${id}`, { method: "DELETE" });
    if (!res.ok) {
        const err = await res.json();
        alert("Ошибка при удалении: " + (err.detail || JSON.stringify(err)));
        return;
    }

    idInput.value = "";

    await loadUsers();
}

// назначаем обработчики кнопок
document.getElementById("addBtn").addEventListener("click", addUser);
document.getElementById("delBtn").addEventListener("click", delUser);

// загружаем список при старте
loadUsers();