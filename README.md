# Payment Service

Асинхронный микросервис для обработки платежей с использованием Outbox-паттерна, RabbitMQ и PostgreSQL.

## Требования

- Docker (версия 20.10+)
- Docker Compose (версия 2.0+)
- Git (опционально)

## Быстрый запуск

1. **Клонируйте репозиторий** (если ещё не сделали):
   ```bash
   git clone https://github.com/your-repo/payment-service.git
   cd payment-service
   ```
2. Создайте файл .env в корне проекта:

    ```ini
    DATABASE_URL=postgresql+asyncpg://postgres:postgres@postgres:5432/payments
    RABBITMQ_URL=amqp://guest:guest@rabbitmq:5672/
    API_KEY=test-api-key
    ```
3. Запустите сервисы через Docker Compose:

   ```bash
   docker-compose up -d --build
   ```
   
    Это поднимет:

   - PostgreSQL (порт 5432)
   - RabbitMQ (порты 5672, 15672)
   - API-сервер (порт 8000)
   - Consumer (обработчик платежей)
   - Outbox Worker (отправка событий в очередь)

4. Выполните миграции базы данных:

   ```bash
   docker-compose exec api alembic revision --autogenerate -m "initial"
   docker-compose exec api alembic upgrade head
   ```
5. Проверьте, что все контейнеры запущены:

    ```bash
    docker-compose ps
   ```

## Проверка работы
### Создание платежа
    
```bash
    curl -X POST http://localhost:8000/api/v1/payments \
      -H "X-API-Key: test-api-key" \
      -H "Idempotency-Key: unique-key-123" \
      -H "Content-Type: application/json" \
      -d '{
        "amount": 100.50,
        "currency": "RUB",
        "description": "Тестовый платеж",
        "webhook_url": "https://webhook.site/your-test-url"
      }'
   ```

Ответ (202 Accepted):

```json
{
  "payment_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "pending",
  "created_at": "2026-03-24T15:46:54.123456"
}
```
### Получение информации о платеже
Замените {payment_id} на полученный идентификатор:

```bash
  curl http://localhost:8000/api/v1/payments/{payment_id} \
  -H "X-API-Key: test-api-key"
```
### Логи
Посмотреть логи consumer (обработка платежей):

```bash
  docker-compose logs -f consumer
```
Посмотреть логи outbox worker (отправка событий в RabbitMQ):

```bash
  docker-compose logs -f outbox_worker
```
### Остановка сервисов
```bash
  docker-compose down
```

Чтобы также удалить данные (volumes):

```bash
  docker-compose down -v
```
## Структура проекта (кратко)
- app/ — исходный код сервиса
    - api/ — эндпоинты FastAPI
    - consumers/ — обработчик очереди RabbitMQ
    - workers/ — воркер outbox
    - models/ — SQLAlchemy модели и Pydantic схемы
    - services/ — бизнес-логика
    - utils/ — утилиты (webhook, retry)
- migrations/ — миграции Alembic
- docker/ — Dockerfile для сервисов
- docker-compose.yml — оркестрация
- .env — переменные окружения

## Примечания
- Для тестирования webhook можно использовать сервис webhook.site.
- Если нужно пересобрать образы после изменений: docker-compose up -d --build.
- Для выполнения команд внутри контейнера API используйте docker-compose exec api ....
