# Используем официальный образ Python 3.13
FROM python:3.13-slim

# Устанавливаем рабочую директорию в контейнере
WORKDIR /app

# Копируем requirements.txt сначала (для кэширования зависимостей)
COPY requirements.txt .

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем остальные файлы проекта
COPY . .

# Указываем порт, который будет использовать приложение
EXPOSE 5004

# Команда для запуска приложения
CMD ["python", "app.py"]