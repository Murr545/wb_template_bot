from src.worker.handler import MessageHandler


class Worker:
    def __init__(self):
        self.handler = MessageHandler()

    async def process_message(self, message):
        await self.handler.process(message)
