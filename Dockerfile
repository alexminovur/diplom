# 1. Базовый образ Python
FROM python:3.13-slim

# 2. Установка зависимостей системы
RUN apt-get update && apt-get install -y build-essential curl git && rm -rf /var/lib/apt/lists/*

# 3. Установка Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -
ENV PATH="/root/.local/bin:$PATH"

# 4. Рабочая директория
WORKDIR /app

# 5. Копируем файлы Poetry
COPY pyproject.toml /app/

# 6. Устанавливаем зависимости через Poetry без установки проекта
RUN poetry config virtualenvs.create false && poetry install --no-root

# 7. Копируем код
COPY backend/src /app/src
COPY frontend /app/frontend

# 8. Открываем порт для FastAPI
EXPOSE 8000

# 9. Команда запуска
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload", "--app-dir", "/app/src"]