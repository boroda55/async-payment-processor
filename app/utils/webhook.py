# app/utils/webhook.py
import aiohttp
import asyncio
import logging

logger = logging.getLogger(__name__)

async def send_webhook_with_retry(url: str, payload: dict, max_retries=3, base_delay=1):
    for attempt in range(1, max_retries + 1):
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload, timeout=10) as resp:
                    if resp.status in (200, 201, 202, 204):
                        logger.info(f"Webhook sent to {url}, attempt {attempt}")
                        return
                    else:
                        logger.warning(f"Webhook failed with status {resp.status}, attempt {attempt}")
        except Exception as e:
            logger.error(f"Webhook error: {e}, attempt {attempt}")
        await asyncio.sleep(base_delay * (2 ** (attempt - 1)))
    logger.error(f"Webhook failed after {max_retries} attempts: {url}")