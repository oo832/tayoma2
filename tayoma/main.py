import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram import types
from aiogram.filters import Command
from aiogram import types
from config.config import logger, BOT_TOKEN
from handlers import base, conversion, stats
from services.utils import UserState, ConversionStats

async def main():
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    user_state = UserState()
    conversion_stats = ConversionStats()

    dp.message.register(base.cmd_start, Command("start"))
    dp.message.register(base.cmd_reset, Command("reset"))
    dp.message.register(stats.cmd_stats, Command("stats"))
    dp.message.register(conversion.handle_document, F.document)
    
    dp.callback_query.register(base.start_conversion, F.data == "start_conversion")
    dp.callback_query.register(conversion.select_language, F.data.startswith("select_lang_"))
    dp.callback_query.register(conversion.select_format, F.data.startswith("select_format_"))
    dp.callback_query.register(stats.show_stats, F.data == "show_stats")
    
    # Store bot instance for handlers
    conversion.bot = bot
    base.bot = bot
    stats.bot = bot

    try:
        logger.info("Bot started polling")
        await dp.start_polling(bot, user_state=user_state, stats=conversion_stats)
    except Exception as e:
        logger.critical(f"Bot crashed: {str(e)}")
    finally:
        await bot.session.close()

if __name__ == '__main__':
    asyncio.run(main())