import uvicorn
from fastapi import FastAPI
from contextlib import asynccontextmanager
from threading import Thread


from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse

# from backend.src.api import users, options, schedules
# from backend.src.api.users import router
# from backend.src.api.auth import router as auth_router
# from backend.src.api import orders
# from backend.src.database import init_db

from src.api import users, options, schedules, orders
from src.api.users import router
from src.api.auth import router as auth_router
from src.database import init_db


# from tg_bot.bot import run_bot


from src.tg_bot.bot import run_bot
from pathlib import Path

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
    allow_origins=["*"],  # или твой фронтовый домен
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(users.router, prefix="/api")
app.include_router(options.router, prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(orders.router, prefix="/api")
app.include_router(schedules.router, prefix="/api")

# Thread(target=run_bot, daemon=True).start()

# if __name__ == "__main__":
#     uvicorn.run(
#         "main:app",
#         host="0.0.0.0",
#         port=8000,
#         reload=True
#     )

# для запуска из консоли:
# uvicorn src.main:app --reload --host 0.0.0.0 --port 8000