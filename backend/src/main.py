import uvicorn
from fastapi import FastAPI
from contextlib import asynccontextmanager
from threading import Thread


from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse

from backend.src.api import users, options
from backend.src.api.users import router
from backend.src.api.auth import router as auth_router
from backend.src.api import orders
from backend.src.database import init_db

from backend.src.tg_bot.bot import run_bot

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent  # это корень проекта
FRONTEND_SIMPLE_DIR = BASE_DIR / "frontend_simple"

@asynccontextmanager
async def lifespan(app: FastAPI):
    # выполняется при старте
    await init_db()
    yield
    # выполняется при завершении (можно закрыть соединения и т.п.)


app = FastAPI(
    title="Diplom",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(users.router)
app.include_router(options.router)
app.include_router(auth_router)
app.include_router(orders.router)

# Thread(target=run_bot, daemon=True).start()


# Указываем путь к фронтенду
frontend_dir = Path(__file__).resolve().parent.parent.parent / "frontend_simple"

# Подключаем статику (CSS, JS и т. д.)
app.mount("/static", StaticFiles(directory=FRONTEND_SIMPLE_DIR), name="static")

# Главная страница
@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    index_path = FRONTEND_SIMPLE_DIR / "index.html"
    return index_path.read_text(encoding="utf-8")

if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)