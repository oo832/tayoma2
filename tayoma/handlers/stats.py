from aiogram import Bot, types
from config.config import logger
from services.utils import ConversionStats

bot: Bot = None  # Will be set from main.py

async def cmd_stats(message: types.Message, stats: ConversionStats):
    await message.answer(
        f"📊 Статистика бота:\n"
        f"• Всего конвертаций: {stats.total_conversions}\n"
        f"• Успешных: {stats.successful_conversions}\n"
        f"• Ошибок: {stats.failed_conversions}"
    )

async def show_stats(callback: types.CallbackQuery, stats: ConversionStats):
    await cmd_stats(callback.message, stats)
    await callback.answer()