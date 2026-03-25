import asyncio
from sqlalchemy import select, update
from app.db.session import async_session
from app.models.payment import Outbox
from app.brokers.rabbitmq import broker, PaymentCreatedEvent

async def process_outbox():
    while True:
        async with async_session() as db:
            result = await db.execute(
                select(Outbox).where(Outbox.processed_at.is_(None)).limit(100)
            )
            events = result.scalars().all()

            for event in events:
                try:
                    await broker.publish(
                        PaymentCreatedEvent(payment_id=str(event.aggregate_id)),
                        queue="payments.new",
                    )
                    await db.execute(
                        update(Outbox)
                        .where(Outbox.id == event.id)
                        .values(processed_at=datetime.utcnow())
                    )
                    await db.commit()
                except Exception as e:
                    await db.execute(
                        update(Outbox)
                        .where(Outbox.id == event.id)
                        .values(attempts=Outbox.attempts + 1, last_error=str(e))
                    )
                    await db.commit()
        await asyncio.sleep(5)