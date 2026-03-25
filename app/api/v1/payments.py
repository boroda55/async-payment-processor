from uuid import UUID
from fastapi import APIRouter, Depends, Header, status, HTTPException
from app.api.deps import verify_api_key, get_db
from app.services.payment_service import create_payment
from app.models.schemas import PaymentCreate, PaymentResponse
from app.models.payment import Payment  # важно: импорт модели

router = APIRouter(prefix="/api/v1/payments", tags=["payments"])

@router.post("/", status_code=status.HTTP_202_ACCEPTED)
async def create_payment_endpoint(
    payment: PaymentCreate,
    idempotency_key: str = Header(..., alias="Idempotency-Key"),
    db=Depends(get_db),
    _=Depends(verify_api_key),
):
    payment_obj = await create_payment(db, payment, idempotency_key)
    return PaymentResponse(
        payment_id=payment_obj.id,
        status=payment_obj.status,
        created_at=payment_obj.created_at,
    )

@router.get("/{payment_id}")
async def get_payment(
    payment_id: UUID,
    db=Depends(get_db),
    _=Depends(verify_api_key),
):
    payment = await db.get(Payment, payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment