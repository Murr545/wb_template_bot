import asyncio
import json

import aio_pika

from src.core.config import settings
from src.worker.worker_test import Worker


class RabbitMQClient:
    def __init__(self, url: str, queue_name: str):
        self.url = url
        self.queue_name = queue_name

    async def send_message(self, data: dict):
        connection = await aio_pika.connect_robust(self.url)
        async with connection:
            channel = await connection.channel()
            message = aio_pika.Message(body=json.dumps(data).encode())
            await channel.default_exchange.publish(message, routing_key=self.queue_name)

    async def consume_messages(self, callback):
        connection = await aio_pika.connect_robust(self.url)
        async with connection:
            channel = await connection.channel()
            queue = await channel.declare_queue(self.queue_name, durable=True)
            await queue.consume(callback)
            print("Ожидание сообщений...")
            await asyncio.Future()


async def main():
    worker = Worker()
    client = RabbitMQClient(settings.RABBITMQ_URL, settings.QUEUE_NAME)
    await client.consume_messages(worker.process_message)


if __name__ == "__main__":
    asyncio.run(main())
