import random
import asyncio
from datetime import datetime
from sqlalchemy import select, update
from app.db.session import async_session
from app.models.payment import Payment, PaymentStatus
from app.brokers.rabbitmq import broker, PaymentCreatedEvent
from app.utils.webhook import send_webhook_with_retry
from faststream.rabbit import RabbitQueue

queue = RabbitQueue("payments.new", durable=True)

@broker.subscriber(queue)
async def handle_payment_created(event: PaymentCreatedEvent):
    payment_id = event.payment_id
    delay = random.uniform(2, 5)
    await asyncio.sleep(delay)
    success = random.random() < 0.9
    status = PaymentStatus.SUCCEEDED if success else PaymentStatus.FAILED

    async with async_session() as db:
        stmt = (
            update(Payment)
            .where(Payment.id == payment_id)
            .values(status=status, processed_at=datetime.utcnow())
            .returning(Payment)
        )
        result = await db.execute(stmt)
        payment = result.scalar_one()
        await db.commit()

    webhook_payload = {
        "payment_id": str(payment.id),
        "status": payment.status,
        "amount": str(payment.amount),
        "currency": payment.currency,
    }
    await send_webhook_with_retry(payment.webhook_url, webhook_payload)