# Тестовое задание Django + Stripe

Сделала простой Django-проект для оплаты через Stripe.

Что есть:

- `GET /item/{id}` — страница товара с кнопкой Buy
- `GET /buy/{id}` — создает Stripe Checkout Session и возвращает `session.id`
- `GET /buy-order/{id}` — оплата сразу нескольких товаров (Order)
- `GET /intent/{id}` — пример через Payment Intent
- Админка с моделями `Item`, `Order`, `Discount`, `Tax`
- Запуск через Docker
- Настройки через `.env`

## Быстрый запуск через Docker

1. В `.env` вставить тестовые ключи Stripe:

- `STRIPE_SECRET_KEY_USD`
- `STRIPE_PUBLISHABLE_KEY_USD`
- `STRIPE_SECRET_KEY_EUR`
- `STRIPE_PUBLISHABLE_KEY_EUR`

2. Запустить:

```bash
docker compose up --build
```

3. Открыть:

- `http://127.0.0.1:8000/item/1`
- `http://127.0.0.1:8000/admin`

Данные админа (локально в Docker):

- Логин: `admin`
- Пароль: `admin12345`

## Как проверить

Примеры:

```bash
curl -X GET http://127.0.0.1:8000/item/1
curl -X GET http://127.0.0.1:8000/buy/1
curl -X GET http://127.0.0.1:8000/buy-order/1
curl -X GET http://127.0.0.1:8000/intent/1
```

Тесты:

```bash
python manage.py test
```

## Что по моделям

- `Item`: `name`, `description`, `price`, `currency`
- `Order`: набор `Item`
- `Discount`: скидка
- `Tax`: налог

Все модели доступны в админке.

## Деплой (Render)

В проекте есть `render.yaml`.

Тестовый админ (для быстрого входа):

- Логин: `admin`
- Пароль: `admin12345`
