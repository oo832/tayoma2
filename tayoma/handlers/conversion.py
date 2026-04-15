from aiogram import Bot, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, FSInputFile
from config.config import logger, LANGUAGE_MAPPING, SUPPORTED_FORMATS
from services.converter import convert_to_mp3_with_progress
from services.file_handlers import handle_uploaded_file
from services.utils import UserState
from pathlib import Path

bot: Bot = None  # Will be set from main.py

async def select_language(callback: CallbackQuery, user_state: UserState):
    lang_code = callback.data.split("_")[-1]
    user_state.selected_language = lang_code
    
    await callback.message.edit_text(
        f"Выбран язык: {LANGUAGE_MAPPING.get(lang_code, 'Английский')}\n"
        "Теперь выберите формат файла:"
    )
    
    format_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=format_name, callback_data=f"select_format_{format_code}")]
        for format_code, format_name in SUPPORTED_FORMATS.items()
    ])
    await callback.message.answer("Выберите формат файла:", reply_markup=format_keyboard)
    await callback.answer()

async def select_format(callback: CallbackQuery, user_state: UserState):
    format_code = callback.data.split("_")[-1]
    user_state.selected_format = SUPPORTED_FORMATS.get(format_code)
    
    await callback.message.edit_text(
        f"Выбран формат: {user_state.selected_format}\n"
        "Теперь отправьте файл для преобразования."
    )
    logger.info(f"User {callback.from_user.id} selected format: {user_state.selected_format}")
    await callback.answer()

async def handle_document(message: Message, user_state: UserState):
    if not user_state.selected_language or not user_state.selected_format:
        await message.answer("Сначала выберите язык и формат для преобразования!")
        return

    success, response = await handle_uploaded_file(
        message=message,
        document=message.document,
        language=user_state.selected_language,
        expected_format=user_state.selected_format.lower(),
        bot=bot
    )
    
    if success:
        for mp3_file in response:
            await message.answer_audio(
                FSInputFile(mp3_file),
                caption=f"Часть аудиофайла: {Path(mp3_file).name}"
            )
    else:
        await message.answer(response)