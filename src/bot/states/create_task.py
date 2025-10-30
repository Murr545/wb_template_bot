from aiogram.fsm.state import StatesGroup, State


class CreateTask(StatesGroup):
    PhotoState = State()
    TextState = State()
    TemplateType = State()
    EditTemplate = State()
    CreateOrder = State()
