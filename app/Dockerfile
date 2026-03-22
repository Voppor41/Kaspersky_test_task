# 1. Берем легкий образ Python
FROM python:3.12-slim

# 2. Устанавливаем системные зависимости (нужны для сборки некоторых библиотек)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 3. Устанавливаем рабочую директорию внутри контейнера
WORKDIR /app

# 4. Копируем файл с зависимостями
COPY requirements.txt .

# 5. Устанавливаем библиотеки
RUN pip install --no-cache-dir -r requirements.txt

# 6. Копируем весь наш код в контейнер
COPY . .

# 7. Создаем папку для загрузок и отчетов
RUN mkdir -p temp_uploads reports