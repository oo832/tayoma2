from aiogram import Bot, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.filters import Command

from config.config import logger, LANGUAGE_MAPPING
from services.utils import UserState

bot: Bot = None  # Will be set from main.py

async def cmd_start(message: Message):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Начать конвертацию", callback_data="start_conversion")],
        [InlineKeyboardButton(text="Статистика", callback_data="show_stats")]
    ])
    await message.answer(
        "Привет! Я бот для преобразования PDF и FB2 в MP3.\n"
        "Нажмите кнопку ниже, чтобы начать.",
        reply_markup=keyboard
    )
    logger.info(f"User {message.from_user.id} started the bot.")

async def cmd_reset(message: Message, user_state: UserState):
    user_state.reset()
    await message.answer("Выбранный язык и формат сброшены. Выберите новый язык и формат для преобразования.")

async def start_conversion(callback: CallbackQuery):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=lang_name, callback_data=f"select_lang_{lang_code}")]
        for lang_code, lang_name in LANGUAGE_MAPPING.items()
    ])
    await callback.message.edit_text(
        "Выберите язык для преобразования:",
        reply_markup=keyboard
    )
    await callback.answer()