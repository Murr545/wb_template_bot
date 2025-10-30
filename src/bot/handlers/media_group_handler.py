import asyncio
from typing import TYPE_CHECKING

from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from src.bot.handlers.photo_storage import save_photo_and_update_state
from src.bot.texts import ru as message_text

if TYPE_CHECKING:
    from src.bot.handlers import BotHandlers


async def handle_album(
        bot_handlers: "BotHandlers", message: Message, state: FSMContext
) -> None:
    """
    Обработка фото из альбома (media group).

    Собирает фото в буфер, создает таску на обработку после таймаута.
    """
    media_group_id = message.media_group_id
    photo = message.photo[-1]
    file_id = photo.file_id
    user_id = message.from_user.id

    data = await state.get_data()
    template_name = data.get("template")
    if not template_name:
        await message.answer("Ошибка: шаблон не задан.")
        return
    order_id = data.get("order_id") or f"{user_id}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}"

    await save_photo_and_update_state(state, user_id, template_name, file_id, order_id)

    # Инициализация буфера и таски для media_group_id
    if media_group_id not in bot_handlers.media_group_buffers:
        bot_handlers.media_group_buffers[media_group_id] = []

    bot_handlers.media_group_buffers[media_group_id].append(file_id)

    if media_group_id not in bot_handlers.media_group_tasks:
        bot_handlers.media_group_tasks[media_group_id] = asyncio.create_task(
            wait_and_process_media_group(bot_handlers, media_group_id, state, message)
        )


async def wait_and_process_media_group(
        bot_handlers: "BotHandlers",
        media_group_id: str,
        state: FSMContext,
        message: Message,
) -> None:
    """
    Ждет 2.5 секунды, чтобы собрать все фото в медиа-группе,
    затем обрабатывает их, отправляя сообщения и переходя по шагам.
    """
    try:
        await asyncio.sleep(2.5)

        photos = bot_handlers.media_group_buffers.pop(media_group_id, [])
        bot_handlers.media_group_tasks.pop(media_group_id, None)

        photos_added = []

        for file_id in photos:
            await update_photos_in_state(state, file_id)
            photos_added.append(file_id)

        data = await state.get_data()
        all_photos = data.get("photos", [])

        await message.answer(
            message_text.PHOTO_FROM_MEDIA_GROUP_SAVED.format(new_photos=len(photos_added))
        )

        required_photos = data.get("required_photos", 0)

        if len(all_photos) >= required_photos:
            from src.bot.handlers.order_flow import continue_to_next_step

            await continue_to_next_step(bot_handlers, message, state, all_photos)
        else:
            await message.answer(
                message_text.LOAD_MORE_PHOTO.format(
                    current=len(all_photos), required=required_photos
                )
            )

        # Можно заменить на logging
        print(f"[DEBUG] Total photos now: {len(all_photos)} → {all_photos}")

    except asyncio.CancelledError:
        pass
    except Exception as e:
        print(f"[ERROR] Ошибка при обработке медиа-группы: {e}")


async def process_single_photo(
        bot_handlers: "BotHandlers", message: Message, state: FSMContext
) -> None:
    """
    Обработка одиночного фото (не из альбома).
    """
    photo = message.photo[-1]
    file_id = photo.file_id
    user_id = message.from_user.id

    data = await state.get_data()
    template_name = data.get("template")
    if not template_name:
        await message.answer("Ошибка: шаблон не задан.")
        return

    order_id = data.get("order_id") or f"{user_id}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}"

    await save_photo_and_update_state(state, user_id, template_name, file_id, order_id)

    await message.reply(
        message_text.PHOTO_FROM_MEDIA_GROUP_SAVED.format(new_photos=1)
    )

    data = await state.get_data()
    all_photos = data.get("photos", [])
    required_photos = data.get("required_photos", 0)

    if len(all_photos) >= required_photos:
        from src.bot.handlers.order_flow import continue_to_next_step

        await continue_to_next_step(bot_handlers, message, state, all_photos)
    else:
        await message.answer(
            message_text.LOAD_MORE_PHOTO.format(
                current=len(all_photos), required=required_photos
            )
        )

    print(f"[DEBUG] Total photos now: {len(all_photos)} → {all_photos}")
