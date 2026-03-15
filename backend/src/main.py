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


app.include_router(users.router, prefix="/api")
app.include_router(options.router, prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(orders.router, prefix="/api")

# Serve frontend static files if build exists.
# In container the built files are copied to /app/frontend/dist; locally may be frontend/dist
static_dir = Path(__file__).resolve().parents[2] / 'frontend' / 'dist'
if not static_dir.exists():
    # fallback to project-root frontend (if running from other CWD)
    static_dir = Path.cwd() / 'frontend' / 'dist'

if static_dir.exists():
    app.mount('/', StaticFiles(directory=str(static_dir), html=True), name='static')

    @app.get('/', response_class=HTMLResponse)
    async def serve_index():
        index_path = static_dir / 'index.html'
        if index_path.exists():
            return HTMLResponse(index_path.read_text(encoding='utf-8'))
        return HTMLResponse('<h1>Index not found</h1>', status_code=404)



# Thread(target=run_bot, daemon=True).start()


if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)