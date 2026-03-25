from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional, Dict, Any

class PaymentCreate(BaseModel):
    amount: float
    currency: str
    description: Optional[str] = None
    payment_metadata: Optional[Dict[str, Any]] = {}
    webhook_url: str

class PaymentResponse(BaseModel):
    payment_id: UUID
    status: str
    created_at: datetime