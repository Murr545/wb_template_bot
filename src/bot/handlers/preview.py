import logging

from aiogram import types
from aiogram.fsm.context import FSMContext
from aiogram.types import FSInputFile

import src.bot.texts.ru as message_text
from src.bot.keyboards.main import confirm_keyboard
from src.bot.services.preview_listener import wait_for_preview
from src.database.image_storage import get_latest_processed_image

logger = logging.getLogger(__name__)


async def finalize_order(
        bot_handlers,
        message: types.Message,
        state: FSMContext,
        user_id: int
) -> None:
    """
    Формирует заказ из данных состояния и запускает генерацию превью.
    """
    data = await state.get_data()
    order = _create_order(data, user_id)

    await state.update_data(order=order)
    await generate_preview(bot_handlers, message, state, is_template=False)


async def generate_preview(
        bot_handlers,
        message: types.Message,
        state: FSMContext,
        is_template: bool = False
) -> None:
    """
    Отправляет заказ на генерацию превью и выводит пользователю результат.
    """
    data = await state.get_data()
    order = data.get("order")
    if not order:
        await message.answer("Ошибка: данные заказа отсутствуют.")
        logger.error("Отсутствуют данные заказа в состоянии пользователя")
        return

    overrides = data.get("overrides", {})
    user_id = order.get("user_id")
    order_id = data.get("order_id")

    logger.debug(f"order_id: {order_id}")
    logger.debug(f"Отправляем в rabbit заказ: {order}")

    await bot_handlers.rabbit_client.send_message({
        **order,
        "preview": True,
        "is_template": is_template,
        "overrides": overrides,
        "order_id": order_id
    })
    logger.debug("Сообщение отправлено в rabbit")

    # Ждём подтверждения, что превью готово
    ready = await wait_for_preview(user_id, timeout=30)
    if not ready:
        await message.answer(message_text.PREVIEW_TIMEOUT)
        return

    # Получаем изображение из базы
    image_path = await get_latest_processed_image(user_id, order.get("template_type"))

    if not image_path:
        await message.answer(message_text.PREVIEW_NOT_READY)
        return

    try:
        await message.answer_photo(
            photo=FSInputFile(image_path),
            caption="Превью шаблона" if is_template else "Ваше превью готово",
            reply_markup=None if is_template else confirm_keyboard
        )
    except Exception as e:
        logger.error("Ошибка при отправке превью", exc_info=True)
        await message.answer("Произошла ошибка при отправке превью 😢")


def _create_order(data: dict, user_id: int) -> dict:
    """
    Помогает формировать словарь заказа из данных состояния.
    """
    return {
        "user_id": str(user_id),
        "template_type": data.get("template"),
        "photos": data.get("photos", [])[:data.get("required_photos", 0)],
        "texts": data.get("texts", [])[:data.get("required_texts", 0)]
    }
