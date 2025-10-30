import asyncio
import json

import aio_pika

from src.core.config import settings


async def send_preview_ready(user_id):
    connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
    async with connection:
        channel = await connection.channel()
        exchange = await channel.declare_exchange("preview_exchange", aio_pika.ExchangeType.FANOUT)
        message = aio_pika.Message(body=json.dumps({
            "user_id": user_id,
            "status": "ready",
        }).encode())
        await asyncio.sleep(1)
        print("Message body:", message.body.decode())
        await exchange.publish(message, routing_key="")
