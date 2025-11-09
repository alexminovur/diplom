const API_URL = "http://127.0.0.1:8000/users";

async function loadUsers() {
    const res = await fetch(API_URL);
    const users = await res.json();
    const list = document.getElementById("users");
    list.innerHTML = users.map(u => `<p>${u.id}. ${u.name} — ${u.email}</p>`).join("");
}

async function addUser() {
    const name = document.getElementById("name").value;
    const email = document.getElementById("email").value;

    await fetch(API_URL, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({name, email})
    });

    await loadUsers(); // обновляем список
}

loadUsers();