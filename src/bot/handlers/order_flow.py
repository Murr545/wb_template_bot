from typing import List

from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from src.bot.handlers.utils import get_editable_text_elements

from src.bot.handlers.preview import generate_preview, finalize_order
from src.bot.states.create_task import CreateTask
from src.bot.texts import ru as message_text
from src.database.get_model import get_template_by_code


async def continue_to_next_step(
        bot_handlers, message: Message, state: FSMContext, photos: List[str]
) -> None:
    """
    Продолжает выполнение после загрузки фотографий,
    проверяет, надо ли запросить тексты, или завершает заказ.
    """
    data = await state.get_data()
    required_texts = data.get("required_texts", 0)
    required_photos = data.get("required_photos", 0)

    texts = data.get("texts", [])[:required_texts]
    photos = photos[:required_photos]

    order = {
        "user_id": str(message.from_user.id),
        "template_type": data.get("template"),
        "photos": photos,
        "texts": texts,
    }
    await state.update_data(order=order, overrides={})

    await generate_preview(bot_handlers, message, state, is_template=True)

    template_settings = data.get("template_settings")
    if not template_settings:
        template_settings = await get_template_by_code(data["template"])
        await state.update_data(template_settings=template_settings)

    elements = template_settings.get("elements", [])
    editable_texts = list(get_editable_text_elements(elements))
    first_display_name = editable_texts[0].get("display_name") if editable_texts else "подписи"

    if required_texts > 0:
        await message.answer(
            message_text.ENTER_IMAGE_TEXT_AMOUNT.format(
                display_name=first_display_name, required=required_texts
            )
            # reply_markup=get_skip_inline_keyboard()
        )
        await state.set_state(CreateTask.TextState)
    else:
        await finalize_order(message, state, message.from_user.id)
