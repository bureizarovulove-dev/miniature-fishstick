import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from dotenv import load_dotenv

from handlers.email import router as email_router
from handlers.location import router as location_router
from handlers.phone import router as phone_router
from handlers.photo import router as photo_router
from handlers.username import router as username_router
from utils.logger import setup_logging


def create_dispatcher() -> Dispatcher:
    dp = Dispatcher()
    dp.include_router(phone_router)
    dp.include_router(username_router)
    dp.include_router(email_router)
    dp.include_router(photo_router)
    dp.include_router(location_router)
    return dp


async def main() -> None:
    load_dotenv()
    setup_logging()

    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("BOT_TOKEN is empty in .env")

    bot = Bot(token=token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = create_dispatcher()

    logging.info("Bot started")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
