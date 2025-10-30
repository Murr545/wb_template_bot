from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from src.bot.handlers import BotHandlers
from src.bot.handlers.editing import handle_editing_choice, handle_element_edit, handle_edit_input, \
    handle_delete_element
from src.bot.keyboards.editing import get_edit_buttons
from src.bot.states.create_task import CreateTask

router = Router()


@router.callback_query(F.data.in_({"edit", "confirm"}))
async def handle_edit_choice_router(callback: CallbackQuery, state: FSMContext, bot_handlers: BotHandlers):
    await handle_editing_choice(bot_handlers, callback, state)


@router.callback_query(F.data.startswith("edit_"))
async def handle_element_router(callback: CallbackQuery, state: FSMContext):
    await handle_element_edit(callback, state)


@router.callback_query(F.data.startswith("page_"))
async def handle_page_navigation(callback: CallbackQuery, state: FSMContext):
    page = int(callback.data.split("_")[1])

    data = await state.get_data()
    template = data.get("template_settings", {}).get("elements")
    if not template:
        await callback.answer("Шаблон не найден", show_alert=True)
        return

    keyboard = get_edit_buttons(template, page=page)

    await callback.message.edit_reply_markup(reply_markup=keyboard)
    await callback.answer()


@router.message(CreateTask.EditTemplate)
async def handle_edit_router(message: Message, state: FSMContext, bot_handlers: BotHandlers):
    data = await state.get_data()
    if data.get("current_edit"):
        await handle_edit_input(bot_handlers, message, state)


@router.callback_query(F.data == "delete_element")
async def handle_delete_element_router(callback: CallbackQuery, state: FSMContext, bot_handlers: BotHandlers):
    await handle_delete_element(callback, state, bot_handlers)


@router.callback_query()
async def handle_any_callback(callback: CallbackQuery):
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.answer()
