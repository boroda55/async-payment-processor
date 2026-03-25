import asyncio
from datetime import datetime
from sqlalchemy import select, update
from app.db.session import async_session
from app.models.payment import Outbox
from app.brokers.rabbitmq import broker, PaymentCreatedEvent

async def process_outbox():
    await broker.connect()
    try:
        while True:
            async with async_session() as db:
                result = await db.execute(
                    select(Outbox).where(Outbox.processed_at.is_(None)).limit(100)
                )
                events = result.scalars().all()

                for event in events:
                    try:
                        print(f"Publishing event for {event.aggregate_id}")
                        await broker.publish(
                            PaymentCreatedEvent(payment_id=str(event.aggregate_id)),
                            queue="payments.new",
                        )
                        print("Published")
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
    finally:
        await broker.close()

if __name__ == "__main__":
    asyncio.run(process_outbox())