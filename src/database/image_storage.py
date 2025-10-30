import logging
from io import BytesIO
from pathlib import Path
from typing import List, Optional

import aiohttp
from PIL import Image
from sqlalchemy import select

from src.core.config import settings
from src.database.database import get_session
from src.database.models import UserImage

logger = logging.getLogger(__name__)


def get_file_path(image: UserImage) -> Path:
    """Возвращает полный путь к обработанному файлу на диске."""
    return Path(settings.PROCESSED_PATH) / image.image_id


async def save_image_to_db(
        user_id: int,
        template_name: str,
        image_id: str,
        image_type: str,
        order_id: str,
) -> None:
    async with get_session() as session:
        image = UserImage(
            user_id=int(user_id),
            template_name=template_name,
            image_type=image_type,
            image_id=image_id,
            order_id=order_id,
        )
        logger.info(
            f"💾 Сохраняю в БД: user_id={user_id}, template={template_name}, "
            f"type='{image_type}', image_id={image_id}, order_id={order_id}"
        )
        session.add(image)
        await session.commit()


async def get_latest_processed_image(user_id: int, template_name: str) -> Optional[Path]:
    async with get_session() as session:
        logger.debug(f"Ищу processed для user_id={user_id}, template_name='{template_name}'")
        result = await session.execute(
            select(UserImage)
            .where(UserImage.user_id == int(user_id))
            .where(UserImage.template_name == template_name)
            .where(UserImage.image_type == "processed")
            .order_by(UserImage.id.desc())
            .limit(1)
        )
        image = result.scalar_one_or_none()

        if image:
            file_path = get_file_path(image)
            if file_path.exists():
                logger.debug(f"🕒 Последнее изображение найдено: {file_path}")
                return file_path
            else:
                logger.warning(f"❌ Файл {file_path} не найден на диске.")
        else:
            logger.info(f"Нет processed изображений для user_id={user_id}, template_name={template_name}")
        return None


async def get_images_as_pil(
        user_id: int,
        template_name: str,
        image_type: str = "original",
        bot_token: Optional[str] = None,
        order_id: Optional[str] = None,
        limit: int = 10,
) -> List[Image.Image]:
    if not bot_token:
        raise ValueError("❗️You must provide a bot_token to download files from Telegram.")

    async with get_session() as session:
        query = (
            select(UserImage)
            .where(UserImage.user_id == int(user_id))
            .where(UserImage.template_name == template_name)
            .where(UserImage.image_type == image_type)
        )

        if order_id is not None:
            query = query.where(UserImage.order_id == order_id)

        query = query.order_by(UserImage.created_at.asc()).limit(limit)

        result = await session.execute(query)
        images = result.scalars().all()

    if not images:
        logger.info(f"⚠️ Нет изображений типа '{image_type}' для user_id={user_id}, order_id={order_id}")
        return []

    pil_images = []
    base_url = f"https://api.telegram.org/bot{bot_token}"

    async with aiohttp.ClientSession() as http_session:
        for img in images:
            try:
                # Получаем file_path по file_id
                async with http_session.get(f"{base_url}/getFile?file_id={img.image_id}") as file_id_resp:
                    file_id_data = await file_id_resp.json()
                    if not file_id_data.get("ok"):
                        logger.warning(f"❌ Ошибка getFile для image_id={img.image_id}: {file_id_data}")
                        continue
                    file_path = file_id_data["result"]["file_path"]

                # Загружаем файл
                file_url = f"https://api.telegram.org/file/bot{bot_token}/{file_path}"
                async with http_session.get(file_url) as image_resp:
                    if image_resp.status != 200:
                        logger.warning(f"❌ Ошибка загрузки файла {file_url}: HTTP {image_resp.status}")
                        continue
                    image_bytes = await image_resp.read()
                    pil_img = Image.open(BytesIO(image_bytes)).convert("RGBA")
                    pil_images.append(pil_img)

            except (aiohttp.ClientError, OSError, ValueError) as e:
                logger.error(f"❌ Ошибка обработки изображения {img.image_id}: {e}")

    return pil_images
