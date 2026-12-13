# Workshop Booking System

REST API для записи на мастер-классы. Пользователи смотрят каталог и бронируют
места, администратор управляет мастер-классами.

**Стек:** Python 3.12, Django 5.2, Django REST Framework, PostgreSQL 16
(или SQLite), Docker, Postman.

## Запуск в Docker

```bash
docker compose up --build
```

API будет доступно на `http://localhost:8000/api/`, админ-панель — на
`http://localhost:8000/admin/`. Миграции применяются автоматически, там же
создаётся администратор `admin` / `AdminPass123!`.

Значения по умолчанию рассчитаны на локальную проверку. Для других случаев
скопируйте `.env.example` в `.env` и смените пароли и секретный ключ.

## Локальный запуск без Docker (SQLite)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
export DJANGO_DEBUG=1
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Эндпоинты

Авторизация — заголовок `Authorization: Token <токен>`.

| Метод | URL | Доступ | Назначение |
|---|---|---|---|
| POST | `/api/auth/register/` | все | регистрация, выдаёт токен |
| POST | `/api/auth/login/` | все | вход, выдаёт токен |
| POST | `/api/auth/logout/` | пользователь | отзыв токена |
| GET | `/api/auth/me/` | пользователь | профиль |
| GET | `/api/workshops/` | все | список (`?search=`, `?upcoming=true`, `?page=`) |
| GET | `/api/workshops/{id}/` | все | детали |
| POST | `/api/workshops/` | админ | создать |
| PUT, PATCH | `/api/workshops/{id}/` | админ | изменить |
| DELETE | `/api/workshops/{id}/` | админ | удалить вместе с бронями |
| GET | `/api/workshops/{id}/participants/` | админ | список участников |
| GET | `/api/bookings/` | пользователь | свои брони (`?status=active`) |
| POST | `/api/bookings/` | пользователь | забронировать |
| GET | `/api/bookings/{id}/` | владелец | детали брони |
| PUT, PATCH | `/api/bookings/{id}/` | владелец | изменить число мест |
| DELETE | `/api/bookings/{id}/` | владелец | отменить |

Пример тела запроса на бронирование:

```json
{"workshop_id": 1, "seats": 2}
```

Коды ошибок: 
- `400` — неверные данные, прошедшая дата или отменённая бронь;
- `401` — нет токена;
- `403` — недостаточно прав;
- `404` — объект не найден или
чужой;
- `409` — повторная бронь или не хватает мест.

## Структура

```
config/      настройки и корневые маршруты
users/       модель User с ролями, аутентификация, права доступа
workshops/   модель Workshop, API, бизнес-логика
bookings/    модель Booking, API, бизнес-логика
postman/     коллекция запросов с автотестами
```

Внутри приложения: `models.py` — данные, `serializers.py` — валидация и формат
ответов, `views.py` — контроллеры, `services.py` — бизнес-правила.

## Модель данных

```
User (role: user | admin) 1 ──< Booking >── 1 Workshop
```

## Принятые решения

- **Роли.** При регистрации всегда выдаётся `user`. Администратор создаётся
  командой `createsuperuser` или из переменных `ADMIN_*` при старте в Docker.
- **Вместимость.** Бронь занимает от 1 до 5 мест. Свободные места считаются
  по активным броням, а не хранятся отдельным полем.
- **Гонки.** Создание и изменение брони идут в транзакции с блокировкой строки
  мастер-класса (`select_for_update`). Блокировка работает в PostgreSQL; SQLite
  её игнорирует и подходит только для разработки.
- **Повторная бронь** запрещена проверкой в сервисе и частичным уникальным
  ограничением в БД.
- **Отмена** меняет статус на `cancelled`: история сохраняется, записаться
  можно снова.
- **N+1.** Занятые места считаются через `annotate`, мастер-классы в бронях
  подгружаются `prefetch_related`, участники — `select_related`.

## Тесты

```bash
python manage.py test    # модульные и интеграционные тесты
flake8                   # проверка PEP 8
```

## Postman

1. Импортируйте `postman/workshop_booking.postman_collection.json`.
2. Запустите проект.
3. Откройте **Run collection** и выполните все запросы по порядку.

Отдельное окружение не нужно: `base_url` и учётные данные администратора лежат
в переменных коллекции, токены и id заполняются сами. Из консоли:

```bash
npx newman run postman/workshop_booking.postman_collection.json
```
