# === Builder stage (python deps) ===
FROM python:3.11-slim AS builder

WORKDIR /app

# Устанавливаем инструменты для сборки зависимостей
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl git build-essential libpq-dev gcc ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Копируем манифесты и экспортируем requirements.txt
COPY pyproject.toml poetry.lock* /app/

# Создаём виртуальное окружение и ставим зависимости напрямую через pip (список из pyproject.toml)
RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install --upgrade pip setuptools wheel \
    && /opt/venv/bin/pip install \
        "fastapi>=0.121.3,<0.122.0" \
        "uvicorn[standard]>=0.38.0,<0.39.0" \
        "sqlalchemy>=2.0.44,<3.0.0" \
        "psycopg2-binary>=2.9.11,<3.0.0" \
        "pydantic[email]>=2.12.5,<3.0.0" \
        "python-dotenv>=1.2.1,<2.0.0" \
        "pydantic-settings>=2.11.0,<3.0.0" \
        "asyncpg>=0.30.0,<0.31.0" \
        "greenlet>=3.2.4,<4.0.0" \
        "aiosqlite>=0.21.0,<0.22.0" \
        "python-jose>=3.5.0,<4.0.0" \
        "python-telegram-bot>=22.5,<23.0" \
    && /opt/venv/bin/pip check || true

# Копируем бэкенд-код
COPY backend/ /app/backend

# === Frontend stage ===
FROM node:18-alpine AS frontend
WORKDIR /app/frontend

COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --silent
COPY frontend/ ./
RUN npm run build

# === Final stage ===
FROM python:3.11-slim

WORKDIR /app

# системные зависимости для сборки
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl build-essential libpq-dev gcc ca-certificates netcat-openbsd postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Копируем виртуальное окружение, созданное в builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

RUN /opt/venv/bin/pip install "fastapi>=0.121.3,<0.122.0" || true

ENV PYTHONUNBUFFERED=1

# копируем бэкенд код
COPY backend/ /app/backend

# копируем готовый фронтенд
COPY --from=frontend /app/frontend/dist /app/frontend/dist

EXPOSE 8000

# Запуск приложения
CMD ["uvicorn", "backend.src.main:app", "--host", "0.0.0.0", "--port", "8000"]
