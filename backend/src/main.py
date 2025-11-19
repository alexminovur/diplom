from fastapi import FastAPI
from contextlib import asynccontextmanager

from backend.src.api import users
from backend.src.database import init_db

from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pathlib import Path
import backend.src.models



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
 
app.include_router(users.router)

# Указываем путь к фронтенду
frontend_dir = Path(__file__).resolve().parent.parent.parent / "frontend"

# Подключаем статику (CSS, JS и т. д.)
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Главная страница
@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    index_path = frontend_dir / "index.html"
    return index_path.read_text(encoding="utf-8")

# if __name__ == "__main__":
    # в терминале:    uvicorn backend.src.main:app --reload
