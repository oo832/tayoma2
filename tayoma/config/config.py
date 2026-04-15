import os
import logging
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

file_handler = logging.FileHandler("bot.log")
stream_handler = logging.StreamHandler()

formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(name)s - %(message)s")
file_handler.setFormatter(formatter)
stream_handler.setFormatter(formatter)

logger.addHandler(file_handler)
logger.addHandler(stream_handler)

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("Environment variable BOT_TOKEN is required. Set it in .env or in Railway environment variables.")

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
TEXT_CHUNK_SIZE = 1000  # Уменьшаем размер чанка для более стабильной конвертации
TEMP_FOLDER = "temp_files"

# Поддерживаемые языки для конвертации
LANGUAGE_MAPPING = {
    'ru': 'Русский',
    'en': 'English',
    'fr': 'Français',
    'de': 'Deutsch',
    'es': 'Español'
}

# Поддерживаемые форматы файлов
SUPPORTED_FORMATS = {
    'pdf': 'PDF',
    'fb2': 'FB2'
}

Path(TEMP_FOLDER).mkdir(exist_ok=True)

__all__ = [
    'logger', 'BOT_TOKEN', 'MAX_FILE_SIZE', 'TEXT_CHUNK_SIZE', 'TEMP_FOLDER',
    'LANGUAGE_MAPPING', 'SUPPORTED_FORMATS'
]