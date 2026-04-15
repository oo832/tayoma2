#!/bin/bash

# Путь к директории с временными файлами
TEMP_DIR="/home/tgbot/pdf_fb2_to_mp3_bot/temp_files"

# Удаляем файлы старше 1 часа
find "$TEMP_DIR" -type f -mmin +60 -delete

# Логируем выполнение
echo "$(date): Cleaned up temporary files" >> /var/log/tgbot_cleanup.log