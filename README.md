[![CI](https://github.com/67matchalatte/restaurant-reservation/actions/workflows/ci.yml/badge.svg)](https://github.com/67matchalatte/restaurant-reservation/actions/workflows/ci.yml)
[![Docker](https://img.shields.io/badge/Docker-ready-blue.svg)](docs/deployment.md)
[![SonarCloud](https://sonarcloud.io/api/project_badges/measure?project=67matchalatte_restaurant-reservation&metric=alert_status)](https://sonarcloud.io/dashboard?id=67matchalatte_restaurant-reservation)

# Restaurant Reservation — бронь столиков в ресторане
Проект команды 3 курса «Прикладная информатика» по дисциплине «Программная инженерия», осень 2026/2027.
Основа — индивидуальная работа Т. Бурковой (курс «Проектирование ИС»).

## Проблема и пользователи
Рестораны принимают брони по телефону и в мессенджерах — администратор
тратит время на ручную запись, возможны накладки (двойная бронь, потеря
заявки). Пользователи системы:
- **гости ресторана** — хотят быстро забронировать столик онлайн;
- **администратор** — управляет бронями, видит загрузку зала;
- **менеджер ресторана** — настраивает зал, столики, часы работы.

## Ключевые функции первого релиза
- просмотр свободных столиков на выбранную дату и время;
- оформление брони с указанием имени и телефона гостя;
- отмена брони гостем;
- схема зала с визуальным отображением занятых столиков.

## Состав команды и роли
| Участник       | Стартовая роль | Github |
|----------------|----------------|--------|
| Буркова Татьяна| тимлид         | @tttashattt |
| Исаева Анжелика| аналитик       | @ang-isa |
| Гималова Полина| разработчик+тестировщик | @67matchalatte |

## Как запустить
1. Установите зависимости:
   pip install -r requirements.txt
2. Задайте локальный пароль администратора и случайный секрет сессии (не храните их в Git):
   ```sh
   read -rs ADMIN_PASSWORD; export ADMIN_PASSWORD
   export SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')
   ```
3. Запустите приложение:
   python app.py

   Кабинет администратора: пользователь admin, пароль из ADMIN_PASSWORD.

### Запуск тестов
Для запуска автотестов (включая проверку покрытия) выполните одну команду:
   pytest -v tests/ --cov=services --cov=db --cov-report=term-missing

## Стандарты кодирования и CI
- В проекте настроен линтер **Ruff** (конфигурация в `pyproject.toml`).
- Настроен CI (GitHub Actions), который автоматически запускает линтер и тесты при каждом Pull Request.

## Документация
- [Правила командной работы (CONTRIBUTING.md)](CONTRIBUTING.md)
- [Итоговый отчет по ЛР-6 (REPORT.md)](REPORT.md)
- [Отчет о перекрестном ревью](docs/cross-review.md)
- [Тест-дизайн](docs/testing/test-design.md)
- [Инструкция по развертыванию (Docker)](docs/deployment.md)

## Архитектура и модели

### Диаграммы
- **Диаграмма последовательностей:**
  - [Посмотреть картинку (PNG)](docs/uml/sequence-booking.png)
  - [Исходный код диаграммы (PlantUML)](docs/uml/sequence-booking.puml)
- [C4 — контекст](docs/architecture/c4-context.drawio.png)
- [C4 — контейнеры](docs/architecture/c4-container.drawio.png)

### Архитектурные решения (ADR)
- [ADR-001: хранилище SQLite на MVP](docs/architecture/adr-001-vybor-bazy-dannyh.md)
- [ADR-002: проверка занятости через транзакцию](docs/architecture/adr-002-strategiya-proverki-zanyatosti.md)
- [ADR-003: монолитная архитектура](docs/architecture/adr-003-monolit-i-masshtabirovanie.md)
- [ADR-004: выделение сервисного слоя (SOLID)](docs/refactoring-report.md)

### Ревью и протоколы
- [Протокол выбора базовой модели](docs/model-choice.md)
- [Чек-лист ревью моделей](docs/review-models.md)
- [Качественные сценарии](docs/architecture/quality-scenarios.md)
- [Отчет о разрешении конфликта слияния](docs/merge-conflict.md)

## Дополнительные материалы проверки
- [Дополнительная локальная проверка: баг-репорты, качество и трассировка](docs/burkova/README.md).
