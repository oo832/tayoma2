from pathlib import Path
from aiogram import Bot, types
from config.config import logger, MAX_FILE_SIZE, TEMP_FOLDER
from .converter import convert_to_mp3_with_progress

async def handle_uploaded_file(message: types.Message, document: types.Document, language: str, expected_format: str, bot: Bot):
    try:
        # Бот теперь передается как обязательный параметр из обработчика
        if bot is None:
            raise ValueError("Bot instance is required")
            
        # Проверка размера файла
        if document.file_size > MAX_FILE_SIZE:
            return False, "Файл слишком большой (более 10 MB). Пожалуйста, отправьте файл меньшего размера."

        # Проверка формата файла
        file_extension = Path(document.file_name).suffix.lower()
        if file_extension != f".{expected_format}":
            return False, f"Пожалуйста, отправьте файл в формате {expected_format.upper()}."

        # Скачивание файла
        file_path = Path(TEMP_FOLDER) / document.file_name
        file = await bot.get_file(document.file_id)
        await bot.download_file(file.file_path, destination=str(file_path))

        await message.answer(f"📁 Файл '{document.file_name}' успешно загружен. Начинаю преобразование...")
        logger.info(f"User {message.from_user.id} uploaded file: {file_path}")

        # Конвертация
        success, result = await convert_to_mp3_with_progress(str(file_path), message, language)
        
        # Удаление временных файлов
        file_path.unlink(missing_ok=True)
        if success:
            return True, result
        return False, result

    except Exception as e:
        logger.error(f"File handling error: {str(e)}")
        return False, f"Произошла ошибка при обработке файла: {str(e)}"