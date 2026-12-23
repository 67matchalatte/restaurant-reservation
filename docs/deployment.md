# Инструкция по развертыванию (Docker)

Для запуска приложения в изолированном контейнере выполните следующие команды:

1. Соберите Docker-образ:
   docker build -t restaurant-reservation:v1.0.0 .

2. Запустите контейнер:
   docker run -p 127.0.0.1:5000:5000 restaurant-reservation:v1.0.0

3. Приложение будет доступно по адресу: http://localhost:5000


## Предлагаемая доработка (после v1.0.0)

Для авторизации в кабинете задайте собственный пароль и секрет сессии через
переменные окружения ADMIN_PASSWORD и SECRET_KEY. Не добавляйте пароль в Git.
Пример локального запуска в POSIX-оболочке:

```sh
export ADMIN_PASSWORD=$(python -c 'import secrets; print(secrets.token_urlsafe(24))')
export SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')
docker run --rm -p 127.0.0.1:5000:5000 -e ADMIN_PASSWORD -e SECRET_KEY \
  -v reservation-data:/data -e DB_PATH=/data/reservation.db restaurant-reservation:v1.0.1
```

Имя пользователя admin, пароль — значение ADMIN_PASSWORD, известное оператору.
Сохраните его безопасно (не публикуйте). Перед внешним развёртыванием необходим HTTPS.
В текущей рабочей среде Docker отсутствует, поэтому сборку новой версии
следует подтвердить в CI и на машине с Docker.

## Сетевой интерфейс
При обычном запуске app.py по умолчанию слушает только 127.0.0.1.
В Dockerfile переменная APP_HOST задана для интерфейса контейнера; на хосте
порт публикуется только на 127.0.0.1 (см. команды выше). Для внешнего доступа
необходима отдельная настройка оператора с HTTPS и контролем доступа.
