import logging
from collections import Counter
from datetime import datetime
from typing import List, Dict

from aiogram import types
from aiogram.fsm.context import FSMContext

import src.bot.texts.ru as message_text
from src.bot.states.create_task import CreateTask
from src.database.get_model import get_template_by_code

logger = logging.getLogger(__name__)


def get_editable_elements(elements: List[Dict]) -> List[Dict]:
    """
    Рекурсивно собирает все редактируемые элементы из списка элементов шаблона,
    включая вложенные группы.
    """
    editable = []
    for el in elements:
        if el.get("type") == "group" and el.get("elements"):
            editable.extend(get_editable_elements(el["elements"]))
        elif el.get("editable") is True:
            editable.append(el)
    return editable


async def check_photos(
        callback: types.CallbackQuery,
        state: FSMContext,
        required_photos: int,
        current_photos: List[str],
) -> bool:
    """
    Проверяет, хватает ли у пользователя загруженных фото.
    Если нет — отправляет сообщение и переводит в состояние загрузки фото.
    """
    if len(current_photos) < required_photos:
        await callback.message.answer(message_text.NEED_AMOUNT_PHOTO.format(required=required_photos))
        await state.set_state(CreateTask.PhotoState)
        return False
    return True


async def check_texts(
        callback: types.CallbackQuery,
        state: FSMContext,
        required_texts: int,
        current_texts: List[str],
        editable_texts: List[Dict],
) -> bool:
    """
    Проверяет, хватает ли у пользователя введённых текстов.
    Если нет — отправляет сообщение с подсказкой и переводит в состояние ввода текста.
    """
    next_index = len(current_texts)
    if next_index < len(editable_texts):
        display_name = editable_texts[next_index].get("display_name") or "текст"
    else:
        display_name = "текст"

    if len(current_texts) < required_texts:
        await callback.message.answer(
            message_text.ENTER_IMAGE_TEXT_AMOUNT.format(
                required=required_texts,
                display_name=display_name
            )
        )
        await state.set_state(CreateTask.TextState)
        return False
    return True


async def template_selected(callback: types.CallbackQuery, state: FSMContext):
    """
    Обработка выбора шаблона пользователем.
    Очищает состояние, загружает настройки шаблона, считает обязательные элементы,
    и переводит FSM в нужные состояния для загрузки фото/текста.
    """
    await state.clear()
    selected_template = callback.data.replace("template_", "")

    try:
        template_settings = await get_template_by_code(selected_template)
    except Exception as e:
        logger.error(f"Ошибка при загрузке шаблона {selected_template}: {e}", exc_info=True)
        await callback.message.answer("Ошибка при загрузке шаблона. Попробуйте позже.")
        return

    if not template_settings or "elements" not in template_settings:
        await callback.message.answer(message_text.UNKNOWN_TEMPLATE)
        # Можно предложить список доступных шаблонов:
        # await callback.message.answer("Пожалуйста, выберите шаблон:", reply_markup=await build_template_keyboard())
        return

    editable_elements = get_editable_elements(template_settings["elements"])
    logger.debug(f"Editable elements: {editable_elements}")

    type_counts = Counter(el.get("type") for el in editable_elements)
    required_photos = type_counts.get("image", 0)
    required_texts = type_counts.get("text", 0)

    order_id = f'{callback.from_user.id}_{datetime.now().strftime("%Y%m%d%H%M%S%f")}'
    await state.update_data(
        template=template_settings["code"],
        required_photos=required_photos,
        required_texts=required_texts,
        order_id=order_id
    )

    data = await state.get_data()
    photos = data.get("photos", [])
    texts = data.get("texts", [])

    if not await check_photos(callback, state, required_photos, photos):
        return

    text_elements = [el for el in editable_elements if el.get("type") == "text"]

    if not await check_texts(callback, state, required_texts, texts, text_elements):
        return

    # Если фото и тексты загружены в полном объеме — можно финализировать заказ (если есть такой метод)
    # await bot_handlers.finalize_order(callback.message, state, callback.from_user.id)
