# Базовый образ Python
FROM python:3.12-slim

# Устанавливаем зависимости для PostgreSQL
RUN apt-get update && apt-get install -y libpq-dev gcc && rm -rf /var/lib/apt/lists/*

# Рабочая директория
WORKDIR /app

# Копируем зависимости
COPY requirements.txt .

# Устанавливаем Python-зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь проект
COPY . .

# Создаем директорию для статических файлов
RUN mkdir -p /app/static

# Сборка статических файлов
RUN python manage.py collectstatic --noinput

# Экспонируем порт Django
EXPOSE 8000

# Команда запуска
CMD ["gunicorn", "photo_metadata_project.wsgi:application", "--bind", "0.0.0.0:8000"]