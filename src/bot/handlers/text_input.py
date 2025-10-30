import logging
from typing import List, Optional

from aiogram import types
from aiogram.fsm.context import FSMContext

import src.bot.texts.ru as message_text
from src.bot.handlers import BotHandlers
from src.bot.handlers.preview import generate_preview
from src.database.get_model import get_template_by_code

logger = logging.getLogger(__name__)


def get_editable_text_elements(elements: List[dict]) -> List[dict]:
    """
    Рекурсивно собирает все редактируемые текстовые элементы из структуры шаблона.
    """
    result = []
    for e in elements:
        if e.get("type") == "group":
            result.extend(get_editable_text_elements(e.get("elements", [])))
        elif e.get("type") == "text" and e.get("editable"):
            result.append(e)
    return result


async def handle_text_input(
        bot_handlers: BotHandlers,
        message: types.Message,
        state: FSMContext,
) -> None:
    """
    Обрабатывает ввод текста пользователем:
    - сохраняет текст (или пустую строку при /skip),
    - проверяет, сколько ещё нужно ввести текстов,
    - если все введены — формирует заказ и генерирует превью,
    - иначе — запрашивает следующий текст.
    """
    data = await state.get_data()
    texts: List[str] = data.get("texts", [])
    required: int = data.get("required_texts", 0)
    template_code: Optional[str] = data.get("template")

    # Валидация текста
    user_text = message.text.strip() if message.text else ""
    if user_text == "/skip":
        texts.append("")
    elif not user_text:
        await message.answer("Пожалуйста, введите непустой текст или используйте /skip, чтобы пропустить.")
        return
    else:
        texts.append(user_text)

    await state.update_data(texts=texts)

    # Кэширование настроек шаблона
    template_settings = data.get("template_settings")
    if not template_settings:
        if not template_code:
            await message.answer("Ошибка: не указан шаблон. Попробуйте начать заново.")
            logger.error("template_code отсутствует в состоянии.")
            return
        try:
            template_settings = await get_template_by_code(template_code)
            await state.update_data(template_settings=template_settings)
        except Exception as e:
            await message.answer("Ошибка при загрузке настроек шаблона.")
            logger.error(f"Ошибка get_template_by_code: {e}", exc_info=True)
            return

    elements = template_settings.get("elements", [])
    text_elements = get_editable_text_elements(elements)

    next_index = len(texts)
    if next_index < len(text_elements):
        display_name = text_elements[next_index].get("display_name") or "следующей подписи"
    else:
        display_name = "следующей подписи"

    if len(texts) >= required:
        order = {
            "user_id": str(message.from_user.id),
            "template_type": template_code,
            "photos": data.get("photos", [])[: data.get("required_photos", 0)],
            "texts": texts[:required],
        }
        await state.update_data(order=order)
        await generate_preview(bot_handlers, message, state, is_template=False)
    else:
        left = required - len(texts)
        await message.answer(
            message_text.ENTER_IMAGE_TEXT_SAVED.format(
                index=len(texts),
                left=left,
                display_name=display_name,
            )
            # reply_markup=get_skip_inline_keyboard()  # если есть клавиатура для пропуска
        )
    logger.debug(f"Тексты пользователя: {texts}, осталось: {required - len(texts)}")
