import asyncio
import time
from aiogram.types import Message
from gtts import gTTS
from gtts.tts import gTTSError
from pathlib import Path
import pdfplumber
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor
from config.config import logger, TEXT_CHUNK_SIZE, TEMP_FOLDER

def convert_chunk(text: str, output_path: Path, language: str) -> bool:
    """Конвертирует один чанк текста в MP3"""
    try:
        tts = gTTS(text=text, lang=language, slow=False)
        temp_path = output_path.with_name(f"temp_{output_path.name}")
        tts.save(str(temp_path))
        temp_path.rename(output_path)
        return True
    except Exception as e:
        logger.error(f"Error converting chunk: {str(e)}")
        if temp_path.exists():
            temp_path.unlink()
        return False

async def convert_to_mp3_with_progress(file_path: str, message: Message, language: str = 'en'):
    try:
        if not Path(file_path).is_file():
            logger.error(f"Invalid file: {file_path}")
            return False, "Ошибка: файл не найден"

        file_extension = Path(file_path).suffix.lower()
        text = extract_text(file_path, file_extension)
        if not text:
            return False, "Не удалось извлечь текст из файла"

        text = text.replace('\n', ' ').strip()
        logger.info(f"Extracted text length: {len(text)} characters")
        
        # Увеличиваем размер чанка для уменьшения количества файлов
        chunk_size = 2000
        parts = [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]
        total_parts = len(parts)
        logger.info(f"Split into {total_parts} parts")
        mp3_files = []
        last_progress_update = time.time()

        progress_message = await message.answer("⏳ Начинаю конвертацию... 0%")

        # Создаем пул потоков для параллельной конвертации
        with ThreadPoolExecutor(max_workers=3) as executor:
            futures = []
            
            for idx, part in enumerate(parts, 1):
                mp3_file = Path(TEMP_FOLDER) / f"{Path(file_path).stem}_part{idx}.mp3"
                
                # Запускаем конвертацию в отдельном потоке
                future = executor.submit(convert_chunk, part, mp3_file, language)
                futures.append((future, mp3_file, idx))
                
                # Проверяем завершенные задачи
                for future, mp3_file, idx in futures[:]:
                    if future.done():
                        if future.result():
                            mp3_files.append(str(mp3_file))
                            futures.remove((future, mp3_file, idx))
                            
                            # Обновляем прогресс не чаще чем раз в секунду
                            current_time = time.time()
                            if current_time - last_progress_update >= 1:
                                progress = int((len(mp3_files) / total_parts) * 100)
                                try:
                                    await progress_message.edit_text(f"⏳ Конвертация... {progress}%")
                                    last_progress_update = current_time
                                except Exception as e:
                                    logger.error(f"Error updating progress: {e}")
                
                # Небольшая пауза между запусками новых задач
                await asyncio.sleep(0.1)
            
            # Ждем завершения оставшихся задач
            for future, mp3_file, idx in futures:
                if future.result():
                    mp3_files.append(str(mp3_file))

        if len(mp3_files) == total_parts:
            await progress_message.edit_text("✅ Конвертация завершена!")
            # Сортируем файлы по номеру части
            mp3_files.sort(key=lambda x: int(Path(x).stem.split('_part')[-1]))
            return True, mp3_files
        else:
            return False, "Не все части были успешно сконвертированы"

    except Exception as e:
        logger.error(f"Conversion error: {str(e)}")
        return False, f"Ошибка при конвертации: {str(e)}"

def extract_text(file_path: str, file_extension: str) -> str:
    try:
        logger.info(f"Extracting text from {file_path} (format: {file_extension})")
        if file_extension == '.pdf':
            with pdfplumber.open(file_path) as pdf:
                text = ''.join(page.extract_text() or '' for page in pdf.pages)
                logger.info(f"Extracted {len(text)} characters from PDF")
                return text
        elif file_extension == '.fb2':
            with open(file_path, "r", encoding="utf-8") as f:
                soup = BeautifulSoup(f, "lxml-xml")  # Используем lxml-xml парсер
                text = ' '.join(p.get_text() for p in soup.find_all("p"))
                logger.info(f"Extracted {len(text)} characters from FB2")
                return text
        logger.error(f"Unsupported file format: {file_extension}")
        return ""
    except Exception as e:
        logger.error(f"Text extraction error: {str(e)}")
        return ""