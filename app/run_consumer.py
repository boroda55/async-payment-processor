import asyncio
from app.brokers.rabbitmq import faststream_app
import app.consumers.payment_consumer

async def main():
    await faststream_app.run()

if __name__ == "__main__":
    asyncio.run(main())