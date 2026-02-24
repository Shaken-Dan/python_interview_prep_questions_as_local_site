FROM python:3.11-slim

# 1. Настройки среды
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_DEFAULT_TIMEOUT=100

# 2. Рабочая директория внутри контейнера
WORKDIR /app

# 3. Устанавливаем системные зависимости (если понадобятся)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
 && rm -rf /var/lib/apt/lists/*

# 4. Устанавливаем python‑зависимости
COPY requirements.txt ./requirements.txt
RUN pip install --upgrade pip && pip install -r requirements.txt

# 5. Копируем исходный код
COPY . .

# 6. Открываем порт (документация для человека, Docker сам порт не прокидывает)
EXPOSE 8888

# 7. Команда запуска FastAPI через uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8888"]

