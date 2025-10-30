import asyncio
import json

import aio_pika

from src.core.config import settings


async def wait_for_preview(order_id: str, timeout: int = 30):
    connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
    async with connection:
        channel = await connection.channel()
        exchange = await channel.declare_exchange("preview_exchange", aio_pika.ExchangeType.FANOUT)

        queue = await channel.declare_queue("preview_queue", durable=True)
        await queue.bind(exchange)

        try:
            print("🟢 Waiting for preview...")
            await asyncio.wait_for(wait_preview_event(queue, order_id), timeout=timeout)
            return True  # просто сигнал, что превью готов
        except asyncio.TimeoutError:
            print("⛔ Timeout while waiting for preview")
            return False


async def wait_preview_event(queue, user_id):
    async with queue.iterator() as queue_iter:
        async for message in queue_iter:
            async with message.process():
                body = json.loads(message.body.decode())
                print(f"🐰 Получено сообщение в preview_listener: {body}")
                if str(body.get("user_id")) == str(user_id) and body.get("status") == "ready":
                    return True
