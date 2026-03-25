from faststream import FastStream
from faststream.rabbit import RabbitBroker
from pydantic import BaseModel
from app.config import settings

broker = RabbitBroker(settings.RABBITMQ_URL)
faststream_app = FastStream(broker)

class PaymentCreatedEvent(BaseModel):
    payment_id: str