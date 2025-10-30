import asyncio
import json
from pathlib import Path

from src.core.config import settings
from src.database.get_model import get_template_by_code
from src.database.image_storage import get_images_as_pil, get_latest_processed_image
from src.worker.notifier import send_preview_ready
from src.worker.renderer import CollageRenderer


class MessageHandler:
    def __init__(self):
        self.processed_folder = Path(settings.PROCESSED_PATH).resolve()
        self.font_folder = Path(settings.FONTS_PATH).resolve()
        self.system_images_folder = Path(settings.SYSTEM_IMAGES_PATH).resolve()

        self.processed_folder.mkdir(parents=True, exist_ok=True)
        self.system_images_folder.mkdir(parents=True, exist_ok=True)
        self.font_folder.mkdir(parents=True, exist_ok=True)

        self.renderer = CollageRenderer(self.font_folder, self.system_images_folder, self.processed_folder)

    async def process(self, message):
        async with message.process():
            payload = json.loads(message.body.decode())
            print("📩 Получено сообщение:", payload)

            user_id = payload.get("user_id", "unknown")
            texts = payload.get("texts", [])
            template_type = payload.get("template_type", "universal")
            overrides = payload.get("overrides")
            order_id = payload.get("order_id")
            is_template = payload.get("is_template")
            template_row = await get_template_by_code(template_type)
            if not template_row:
                print(f"❌ Шаблон '{template_type}' не найден в БД")
                return

            photos_pil = await get_images_as_pil(int(user_id), template_type, image_type="original",
                                                 bot_token=settings.BOT_TOKEN, order_id=order_id)
            if not photos_pil:
                print("⚠️ Нет фото в базе для обработки")
                return

            # Подготавливаем словарь data с изображениями и текстом
            data = self._prepare_data(photos_pil, texts, overrides)
            output_path = self.processed_folder / f"{user_id}{'_preview' if payload.get('preview') else ''}.jpg"

            image_id = await self.renderer.render_template(template_row, data, user_id, order_id, is_template)

            print(f"✅ Изображение сохранено с ID: {image_id}")
            for _ in range(10):
                image = await get_latest_processed_image(user_id=user_id, template_name=template_type)
                if image:
                    break
                await asyncio.sleep(1)
            else:
                print("⛔ Обработанное изображение не найдено в БД, сообщение не отправлено")
                return

            await send_preview_ready(user_id)

    def _prepare_data(self, photos_pil, texts, overrides):
        data = {}

        # Картинки
        for i, img in enumerate(photos_pil, start=1):
            data[f"photo_{i}"] = img

        # Просто сохраняем список текстов целиком
        data["texts"] = texts

        # Обрабатываем overrides, если есть
        if overrides:
            for key, value in overrides.items():
                data[key] = value

        return data
