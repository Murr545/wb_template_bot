from pathlib import Path
from typing import Optional

from aiogram import types
from aiogram.fsm.context import FSMContext

import src.bot.texts.ru as message_text
from src.bot.handlers import BotHandlers
from src.bot.handlers.preview import generate_preview
from src.bot.keyboards.editing import get_edit_buttons, get_delete_button
from src.bot.states.create_task import CreateTask
from src.core.config import settings
from src.database.get_model import get_template_by_code


async def handle_editing_choice(
        bot_handlers: BotHandlers,
        callback: types.CallbackQuery,
        state: FSMContext
) -> None:
    """
    Обрабатывает выбор пользователя при редактировании заказа:
    подтверждение или переход к выбору элемента для редактирования.
    """
    if callback.data == "confirm":
        data = await state.get_data()
        await bot_handlers.rabbit_client.send_message({
            **data.get("order", {}),
            "overrides": data.get("overrides", {})
        })
        await callback.message.answer(message_text.ORDER_SEND)
        await state.clear()

    elif callback.data == "edit":
        data = await state.get_data()
        template_code = data.get("order", {}).get("template_type")
        if not template_code:
            await callback.message.answer(message_text.ERROR_TEMPLATE_NOT_FOUND)
            return

        try:
            template = await get_template_by_code(template_code)
        except Exception as e:
            await callback.message.answer(message_text.ERROR_TEMPLATE_LOAD)
            return

        elements = template.get('elements', [])
        buttons = get_edit_buttons(elements)
        await callback.message.answer(message_text.SELECT_EDIT_ELEMENT, reply_markup=buttons)


async def handle_element_edit(
        callback: types.CallbackQuery,
        state: FSMContext
) -> None:
    """
    Устанавливает выбранный элемент для редактирования и предлагает пользователю загрузить новый контент или удалить.
    """
    element_key = callback.data.removeprefix("edit_")
    await state.update_data(current_edit=element_key)
    await callback.message.answer(
        message_text.LOAD_NEW_IMAGE_OR_DELETE,
        reply_markup=get_delete_button()
    )
    await state.set_state(CreateTask.EditTemplate)


async def handle_edit_input(
        bot_handlers: BotHandlers,
        message: types.Message,
        state: FSMContext
) -> None:
    """
    Обрабатывает ввод пользователя при редактировании элемента: фото или текст.
    Сохраняет файл локально при загрузке фото.
    """
    data = await state.get_data()
    element_key: Optional[str] = data.get("current_edit")
    if not element_key:
        await message.answer(message_text.ERROR_NO_ELEMENT_SELECTED)
        return

    overrides = data.get("overrides", {})

    if message.photo:
        try:
            file = await bot_handlers.bot.get_file(message.photo[-1].file_id)
            save_dir = Path(settings.FROM_USER_PATH)
            save_dir.mkdir(parents=True, exist_ok=True)
            save_path = save_dir / f"{message.photo[-1].file_id}.jpg"
            await bot_handlers.bot.download_file(file.file_path, save_path.as_posix())
            overrides[element_key] = str(save_path)
        except Exception:
            await message.answer(message_text.ERROR_FILE_SAVE)
            return
    elif message.text:
        overrides[element_key] = message.text
    else:
        await message.answer(message_text.ERROR_INVALID_INPUT)
        return

    await _update_overrides_and_preview(bot_handlers, message, state, overrides)


async def handle_delete_element(
        callback: types.CallbackQuery,
        state: FSMContext,
        bot_handlers: BotHandlers
) -> None:
    """
    Обрабатывает удаление содержимого выбранного элемента.
    """
    data = await state.get_data()
    element_key: Optional[str] = data.get("current_edit")
    if not element_key:
        await callback.message.answer(message_text.ERROR_NO_ELEMENT_SELECTED)
        return

    overrides = data.get("overrides", {})
    overrides[element_key] = ""

    await _update_overrides_and_preview(bot_handlers, callback.message, state, overrides)
    await callback.message.answer(message_text.ELEMENT_DELETED)
    await callback.answer()


async def _update_overrides_and_preview(
        bot_handlers: BotHandlers,
        message: types.Message,
        state: FSMContext,
        overrides: dict
) -> None:
    """
    Помогает обновить состояние overrides и сбросить current_edit,
    а также запустить генерацию превью.
    """
    await state.update_data(overrides=overrides, current_edit=None)
    await generate_preview(bot_handlers, message, state, is_template=False)
