FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Открываем порт, на котором работает Flask
EXPOSE 5000

# В контейнере слушаем его сетевой интерфейс; публикуйте порт на localhost.
ENV APP_HOST=0.0.0.0

# Запускаем приложение
CMD ["python", "app.py"]
