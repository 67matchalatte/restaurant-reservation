# Классификация замечаний по ISO 25010

| № | Замечание (SonarCloud) | Файл | Характеристика ISO 25010 | Влияние |
|---|---|---|---|---|
| 1 | Make sure disabling CSRF protection is safe here | app.py | Безопасность (Security) | Высокое. Уязвимость к CSRF-атакам. |
| 2 | Omitting "--only-binary :all:" can lead to execution... | ci.yml | Безопасность (Security) | Среднее. Риск атаки на цепочку поставок. |
| 3 | Using dependencies without locking resolved versions... | ci.yml | Безопасность (Security) | Среднее. Непредсказуемые обновления. |
| 4 | Add an "id" attribute to this input field (Booking) | booking.html | Удобство использования (Usability) | Низкое. Проблемы с доступностью (a11y). |
| 5 | Add an "id" attribute to this input field (Catalog) | catalog.html | Удобство использования (Usability) | Низкое. Проблемы с доступностью (a11y). |
| 6 | Add an "id" attribute to this input field (Hall) | hall.html | Удобство использования (Usability) | Низкое. Проблемы с доступностью (a11y). |
| 7 | Make sure using a dynamically formatted SQL query is safe | services.py | Безопасность (Security) | Среднее. Риск SQL-инъекций (ложное срабатывание, запросы параметризованы). |
| 8 | Change this function to not use a hardcoded password | app.py | Безопасность (Security) | Высокое. Пароль в открытом виде. |
| 9 | Remove this redundant "else" statement | app.py | Сопровождаемость (Maintainability) | Низкое. Читаемость кода. |
| 10 | Remove this unused import | db.py | Сопровождаемость (Maintainability) | Низкое. Чистота кода. |
