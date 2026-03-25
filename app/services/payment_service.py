from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from fastapi import HTTPException, status

from app.models.payment import Payment, Outbox, PaymentStatus
from app.models.schemas import PaymentCreate

async def create_payment(db: AsyncSession, payment_data: PaymentCreate, idempotency_key: str):
    existing = await db.execute(
        select(Payment).where(Payment.idempotency_key == idempotency_key)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Payment already processed")

    payment = Payment(
        idempotency_key=idempotency_key,
        amount=payment_data.amount,
        currency=payment_data.currency,
        description=payment_data.description,
        payment_metadata=payment_data.payment_metadata,
        webhook_url=payment_data.webhook_url,
        status=PaymentStatus.PENDING,
    )
    db.add(payment)
    await db.flush()

    outbox_event = Outbox(
        aggregate_id=payment.id,
        event_type="payment.created",
        payload={"payment_id": str(payment.id)},
    )
    db.add(outbox_event)

    await db.commit()
    await db.refresh(payment)
    return payment