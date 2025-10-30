from datetime import datetime
from typing import Optional

from aiogram.fsm.context import FSMContext

from src.database.image_storage import save_image_to_db


async def update_photos_in_state(state: FSMContext, file_id: str) -> None:
    """
    Добавляет новый file_id фото в список photos в состоянии FSMContext.
    """
    data = await state.get_data()
    photos = data.get("photos", [])
    photos.append(file_id)
    await state.update_data(photos=photos)


async def save_photo_and_update_state(
        state: FSMContext,
        user_id: int,
        template_name: str,
        file_id: str,
        order_id: Optional[str] = None,
) -> None:
    """
    Сохраняет фото в базе данных и обновляет состояние FSMContext.

    :param state: FSMContext для текущего пользователя
    :param user_id: ID пользователя
    :param template_name: имя шаблона
    :param file_id: ID файла фото
    :param order_id: ID заказа (если None — сгенерируется новый)
    """
    if order_id is None:
        order_id = f"{user_id}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}"

    await save_image_to_db(
        user_id=user_id,
        template_name=template_name,
        image_id=file_id,
        image_type="original",
        order_id=order_id,
    )

    await update_photos_in_state(state, file_id)
